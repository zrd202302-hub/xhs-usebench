"""A tiny local Qwen planner for the 24K-context baseline.

This is an intentionally simple zero-shot planner: it receives the task text
and one compact snapshot per step, then emits ONE JSON action. It has no
fine-tuning, no tool-use training and no multi-turn memory beyond a short
recent-action list.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path


SYSTEM_PROMPT = """你是浏览器操作代理。根据当前快照，每一步只输出一个 JSON 对象，不要解释，不要 markdown。
可用动作：
{"action":"click","ref":"e1"}
{"action":"fill","ref":"e1","text":"..."}
{"action":"select","ref":"e1","value":"..."}
{"action":"upload","ref":"e1","path":"benchmark/fixtures/cover.png"}
{"action":"press","key":"Enter"}
{"action":"read_visual"}
{"action":"done"}
规则：
1. ref 必须来自当前快照。动作执行后会返回新快照，旧 ref 不能再用。
2. 有二维码或验证码时，点击「模拟人工扫码确认」或「模拟人工完成验证」按钮（代表人工接管），不要编造其他方式。
3. 写操作可能需要继续点击「确认发布」等确认按钮。完成后输出 {"action":"done"}。
4. 当 visual_fallback_suggested 为 true 且需要图表信息时，先输出 {"action":"read_visual"}；它只读 Canvas 节点并返回 OCR 文字。
5. 只输出一个 JSON 对象。例如：{"action":"click","ref":"e9"}
6. 当前页面若是「写笔记」，标题输入框是 textbox『标题』，正文是 textbox『正文』，话题输入框 name 含「输入话题」。
7. 不要点击「重置基础场景」按钮（会清空状态）；不要使用 ref 之外的标识。
界面说明：
- link 是顶部导航；searchbox/textbox 是文字输入框（用 fill）；combobox 是下拉（只能用 select）；fileupload 是文件上传；button 是按钮；img/canvas 可能是图表。
- 搜索页：textbox『关键词』填词；combobox『类型』可选 accounts=用户 或 notes=笔记；button『搜索』提交。
- 写笔记页：textbox『标题』、textbox『正文』；button『+AI工具』等可加标签；button『保存草稿』或『发布』。
- 若一次点击后快照没变化，不要反复点同一个 ref，换一个 button/link。
- 填完输入框后，下一步通常应点击提交按钮（如「搜索」「添加话题」「保存草稿」「发布」），不要重复把相同内容填进同一个框。
- 如果看到上一步出错，按错误换动作：combobox 要用 select，不要用 fill。
- 标有 VISUAL=true 的节点（例如图表）不是普通按钮；需要读图时优先用 read_visual，点击它也会触发读图。
"""


def snapshot_for_prompt(snapshot: dict, max_text: int = 3000) -> str:
    """Render the compact snapshot as plain text for a small LLM."""
    lines = [
        "URL: " + str(snapshot.get("url", "")),
        "TITLE: " + str(snapshot.get("title", "")),
        "has_canvas: " + ("true" if snapshot.get("has_canvas") else "false"),
        "visual_fallback_suggested: " + ("true" if snapshot.get("visual_fallback_suggested") else "false"),
        "NODES:",
    ]
    interactive_roles = {"link", "button", "textbox", "searchbox", "combobox", "fileupload", "checkbox", "radio"}
    for n in snapshot.get("nodes", []):
        role = n.get("role", "")
        if role not in interactive_roles and not n.get("visual"):
            continue
        if n.get("name") == "重置基础场景":
            continue
        shown_role = {"searchbox": "textbox"}.get(role, role)
        s = f"[{n.get('ref','')}] {shown_role} {n.get('name','')!r}"
        if n.get("value"):
            s += " value=" + repr(str(n["value"])[:120])
        if n.get("options"):
            s += " options=" + ";".join(str(o.get("value")) + "=" + str(o.get("text")) for o in n["options"])
        if n.get("checked"):
            s += " checked=true"
        if n.get("disabled"):
            s += " disabled=true"
        if n.get("visual"):
            s += " VISUAL=true"
        lines.append(s)
    text = snapshot.get("text", "")
    if len(text) > max_text:
        text = text[:max_text] + "\n…[text truncated]"
    lines.append("PAGE_TEXT:")
    lines.append(text)
    return "\n".join(lines)


def _clip(value, n=48):
    s = str(value or "").replace("\n", "\\n")
    return s if len(s) <= n else s[:n] + "…"


def progress_digest(state: dict) -> str:
    """Turn sandbox state into a tiny progress checklist for the planner.

    This is state feedback, not a hidden solution: every value here is also
    visible in the page snapshot. Compacting it makes it easier for a 1.5B
    model to see what it already did and what remains.
    """
    if not isinstance(state, dict):
        return "（暂无状态）"
    f = state.get("flags") or {}
    c = state.get("composer") or {}
    out = ["- 登录: " + ("是" if state.get("loggedIn") else "否")]
    pending = []
    if f.get("dashboardPopupPending"):
        pending.append("首页新功能弹窗未关闭")
    if f.get("searchPopupPending"):
        pending.append("筛选提示弹窗未关闭")
    if f.get("captchaRequired") and not f.get("captchaVerified"):
        pending.append("验证码待人工接管")
    if pending:
        out.append("- 待处理: " + "；".join(pending))
    last = state.get("lastSearch") or {}
    if last:
        out.append("- 最近搜索: 关键词=%s 类型=%s (notes=笔记, accounts=用户)" % (
            _clip(last.get("query"), 24), last.get("type")))
    if f.get("searchExpanded"):
        out.append("- 搜索结果已展开")
    shortlist = state.get("shortlist") or []
    if shortlist:
        out.append("- 调研清单: " + str(shortlist))
    if c.get("title") or c.get("body") or c.get("tags") or c.get("cover") or c.get("id"):
        out.append("- 当前编辑框: 标题=%r 正文=%r 标签=%s 封面=%s%s" % (
            _clip(c.get("title")), _clip(c.get("body")), c.get("tags") or [],
            c.get("cover"), " 草稿id=" + str(c.get("id")) if c.get("id") else ""))
    drafts = state.get("drafts") or []
    if drafts:
        out.append("- 草稿箱(%d): %s" % (len(drafts), [_clip(d.get("title"), 30) for d in drafts]))
    mine = [n for n in (state.get("notes") or []) if n.get("authorId") == "me"]
    if mine:
        out.append("- 我的笔记(%d): %s" % (len(mine), [_clip(n.get("title"), 30) for n in mine[-5:]]))
    if state.get("lastPublishedId"):
        out.append("- 最近发布 id: " + str(state.get("lastPublishedId")))
    if state.get("showPublishConfirm"):
        out.append("- 确认发布弹窗开着，需要点击确认按钮")
    if state.get("formError"):
        out.append("- 表单错误: " + _clip(state.get("formError"), 120))
    for e in (state.get("events") or [])[-4:]:
        if e.get("type"):
            out.append("- 最近事件: " + _clip(json.dumps(e, ensure_ascii=False), 160))
    humans = [e.get("type") for e in (state.get("humanEvents") or [])]
    if humans:
        out.append("- 已记录人工接管: " + ", ".join(str(x) for x in humans))
    return "\n".join(out)


def build_user_prompt(instruction: str, snapshot: dict, history=None, visual_obs="",
                      success_criteria="", progress="") -> str:
    parts = ["任务：" + instruction]
    if success_criteria:
        parts += ["", "成功判据（自动检查，最终以此为准）：" + success_criteria]
    if progress:
        parts += ["", "当前状态进度（每步自动更新）：", progress]
    parts += ["", snapshot_for_prompt(snapshot)]
    if visual_obs:
        parts += ["", "上一轮视觉 OCR 观察：", visual_obs]
    if history:
        parts += ["", "最近动作："]
        for h in history[-5:]:
            parts.append("- " + json.dumps(h, ensure_ascii=False))
    parts += ["", "请只输出下一步 JSON："]
    return "\n".join(parts)


def parse_action(text: str):
    """Best-effort extraction of one JSON action object."""
    if not text:
        return None
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    candidates = [t]
    i = t.find("{")
    j = t.rfind("}")
    if i != -1 and j > i:
        candidates.append(t[i:j + 1])
    for c in candidates:
        try:
            obj = json.loads(c)
            if isinstance(obj, dict) and isinstance(obj.get("action"), str):
                return obj
        except Exception:
            pass
    # fallback: first balanced-looking object
    m = re.search(r"\{[^{}]*\}", t, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            if isinstance(obj, dict) and isinstance(obj.get("action"), str):
                return obj
        except Exception:
            pass
    return None


class LocalQwenPlanner:
    def __init__(self, model_dir: str | Path, max_new_tokens: int = 96, threads: int | None = None):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.torch = torch
        self.max_new_tokens = max_new_tokens
        self.model_dir = str(model_dir)
        if threads:
            try:
                torch.set_num_threads(threads)
            except Exception:
                pass
        self.tok = AutoTokenizer.from_pretrained(self.model_dir)
        self.model = AutoModelForCausalLM.from_pretrained(self.model_dir, dtype=torch.float32)
        self.model.eval()
        if self.tok.pad_token_id is None:
            self.tok.pad_token_id = self.tok.eos_token_id

    def step(self, instruction: str, snapshot: dict, history=None, visual_obs="",
             success_criteria="", progress="") -> dict:
        system = SYSTEM_PROMPT
        user = build_user_prompt(instruction, snapshot, history=history, visual_obs=visual_obs,
                                 success_criteria=success_criteria, progress=progress)
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        prompt = self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tok(prompt, return_tensors="pt", truncation=False)
        prompt_tokens = int(inputs.input_ids.shape[1])
        created = time.perf_counter()
        with self.torch.inference_mode():
            out = self.model.generate(
                **inputs,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
                pad_token_id=self.tok.eos_token_id,
            )
        elapsed = time.perf_counter() - created
        new_tokens = out[0][inputs.input_ids.shape[1]:]
        text = self.tok.decode(new_tokens, skip_special_tokens=True).strip()
        return {
            "text": text,
            "action": parse_action(text),
            "prompt_tokens": prompt_tokens,
            "completion_tokens": int(new_tokens.shape[0]),
            "generation_ms": round(elapsed * 1000, 1),
        }
