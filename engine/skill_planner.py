"""Skill-level prompt + parse + dispatch for the tiny-model comparison.

Unlike the ref-level planner in ``llm_planner.py``, this planner never sees a
list of DOM nodes or emits click refs. It chooses a semantic skill and its
arguments (for example ``search`` or ``compose``); :class:`XhsSkills` handles
control lookup. Every prompt contains only the task instruction and the
sandbox state/page text -- not the evaluator's success criteria.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .llm_planner import progress_digest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


SKILL_SYSTEM_PROMPT = """你是浏览器操作代理。每一步只输出一个 JSON 对象，不要解释，不要 markdown。
只能使用下列技能，字段名必须一致：
{"skill":"human_takeover"}                           # 人工扫码确认 / 人工完成验证
{"skill":"refresh_qr"}                               # 刷新过期二维码
{"skill":"dismiss_popup"}                            # 关闭「知道了」提示弹窗
{"skill":"search","keyword":"...","kind":"notes","expand":false}
    # kind="notes" 是笔记，"accounts" 是用户；自动切类型、填词、点搜索，expand=true 会自动展开
{"skill":"expand_results"}                           # 点击展开更多
{"skill":"add_top_results_to_shortlist","count":3}   # 结果按粉丝数降序，取前 count 个加入调研
{"skill":"add_top_account_in_new_tab_to_shortlist","index":0}  # 新标签页打开第 index 个用户主页并加入调研
{"skill":"read_visual_topic"}                        # 读首页 Canvas 热词图，返回 top_topic
{"skill":"compose","title":"...","body":"...","tags":["..."],"cover":"..."}
    # 打开写笔记并填标题/正文/标签/封面；正文来自本地文件时用 body_file 代替 body
{"skill":"compose","title":"...","body_file":"benchmark/fixtures/note.txt"}
{"skill":"save_draft"}                               # 保存草稿，不发布
{"skill":"publish"}                                  # 点发布并点确认发布，等待进入我的笔记
{"skill":"resume_first_draft"}                       # 在我的笔记中打开第一个草稿继续编辑
{"skill":"fill_field","name":"标题","text":"..."}     # 只填一个输入框
{"skill":"click_button","name":"发布"}                # 只点一个按钮
{"skill":"done"}                                     # 目标完成

规则：
1. 一步只做一个技能调用，不要输出数组，不要重复输出同一个步骤。
2. 任务说保存草稿/不要发布时，只能用 save_draft，绝不能调用 publish。
3. search 已经包含选类型、填词、点搜索；不要先填表再搜索。搜索框的筛选弹窗会自动关闭。
4. 要发布时调用一次 publish 即可，它包含「确认发布」，不要再用 click_button 点确认。
5. 看 Canvas 图表时先调用 read_visual_topic，下一步把返回的 top_topic 放进 compose 的 tags。
6. compose 的 tags 是字符串数组；cover 是图片路径；正文来自文件用 body_file，不要把整段文件内容抄进 JSON。
7. 上一步出错时换正确字段或技能，不要重复完全相同的失败调用。
8. 任务的字段值要来自任务原文或工具返回值，不要编造标题、正文和标签。
9. 当进度显示已满足任务时输出 {"skill":"done"}。"""


def build_skill_user_prompt(instruction, state, snapshot, history):
    text = str(snapshot.get("text") or "").strip()
    parts = [
        "任务：" + instruction,
        "",
        "当前状态（自动从页面读取）：",
        progress_digest(state),
        "",
        "页面：" + str(snapshot.get("title") or ""),
    ]
    if snapshot.get("visual_fallback_suggested"):
        parts.append("提示：本页有 Canvas 图表；需要读图时用 read_visual_topic。")
    if text:
        parts += ["", "页面文字（节选）：", text[:900]]
    if history:
        parts += ["", "最近技能调用与返回："]
        for item in history[-5:]:
            parts.append("- " + json.dumps(item, ensure_ascii=False)[:360])
    parts += ["", "请只输出下一步技能 JSON："]
    return "\n".join(parts)


PLAN_SYSTEM_PROMPT = """你是浏览器任务规划器。看完任务和当前状态，一次性给出完整技能计划。
只输出一个 JSON 对象，不要解释，不要 markdown：
{"plan":[技能1, 技能2, ...]}

可用技能（字段名必须一致）：
{"skill":"human_takeover"}                                          # 人工扫码确认 / 人工完成验证
{"skill":"refresh_qr"}                                              # 刷新过期二维码
{"skill":"dismiss_popup"}                                           # 关闭「知道了」提示弹窗
{"skill":"search","keyword":"...","kind":"notes","expand":false}   # notes=笔记, accounts=用户；search 会自己填表并提交
{"skill":"expand_results"}                                          # 点「展开更多」
{"skill":"add_top_results_to_shortlist","count":3}                   # 把页面顺序前 count 个加入调研；结果已按粉丝数降序
{"skill":"add_top_account_in_new_tab_to_shortlist","index":0}        # 新标签页打开第 index 个用户并加入调研
{"skill":"read_visual_topic"}                                        # 返回 top_topic
{"skill":"compose","title":"...","body":"...","tags":["..."],"cover":"..."}
{"skill":"compose","title":"...","body_file":"benchmark/fixtures/note.txt"}
{"skill":"upload_cover","path":"benchmark/fixtures/cover.png"}      # 上传封面；不要 click 封面图，没有 browse_file
{"skill":"save_draft"}                                               # 只存草稿，不发布
{"skill":"publish"}                                                  # 点发布并点确认发布
{"skill":"resume_first_draft"}
{"skill":"fill_field","name":"标题","text":"..."}
{"skill":"click_button","name":"发布"}
{"skill":"done"}

规则：
1. 计划最多 8 步。plan 数组的每个元素必须是 {"skill":"..."} JSON 对象，不能是字符串；只写完成本题所需的步骤。
2. 写草稿任务用 save_draft，绝不能用 publish。发布用一次 publish 就够。
3. search 已包含切类型、填词、点搜索（expand=true 还会点展开）；不要再加 fill_field 去填搜索框。
4. 说“用户/账号/粉丝”时 search 的 kind 必须是 "accounts"；说“笔记”时是 "notes"。没有 filter 或 sort 技能；要粉丝前 N 个时直接用 add_top_results_to_shortlist。
5. 看 Canvas 图表先 read_visual_topic；后面要引用它的 top_topic 时，在参数里写 "{{top_topic}}"。
6. compose 会打开写笔记并填字段，tags 用字符串数组；本地文件正文用 body_file。不需要封面就不要写 cover 字段。
7. 标题、正文、标签必须来自任务原文或工具返回值，不要编造。
8. 当前状态已经完成时用 {"skill":"done"}。

示例格式（值只是占位）：
{"plan":[{"skill":"compose","title":"示例标题","body":"示例正文","tags":["示例标签"]},{"skill":"save_draft"}]}"""


def build_plan_user_prompt(instruction, state, snapshot, history):
    text = str(snapshot.get("text") or "").strip()
    parts = [
        "任务：" + instruction,
        "",
        "当前状态（自动从页面读取）：",
        progress_digest(state),
        "",
        "页面：" + str(snapshot.get("title") or ""),
    ]
    if snapshot.get("visual_fallback_suggested"):
        parts.append("提示：本页有 Canvas 图表；需要读图时用 read_visual_topic。")
    if text:
        parts += ["", "页面文字（节选）：", text[:900]]
    if history:
        parts += ["", "此前执行记录："]
        for item in history[-8:]:
            parts.append("- " + json.dumps(item, ensure_ascii=False)[:360])
    parts += ["", "请输出完整技能计划 JSON："]
    return "\n".join(parts)


def _load_json_from_text(text):
    """Load the first JSON object/list from text (tolerates fences/prose)."""
    if not text:
        return None
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    try:
        return json.loads(t)
    except Exception:
        pass
    dec = json.JSONDecoder()
    for i, ch in enumerate(t):
        if ch not in "{[":
            continue
        try:
            obj, _ = dec.raw_decode(t[i:])
            return obj
        except Exception:
            continue
    return None


def parse_skill_plan(text):
    """Extract a list of skill-call dicts from one model reply."""
    obj = _load_json_from_text(text)
    if obj is None:
        return None
    if isinstance(obj, dict) and "skill" in obj:
        return [obj]  # fallback when the model answers with one step
    if isinstance(obj, dict):
        for key in ("plan", "steps", "skills", "actions"):
            if isinstance(obj.get(key), list):
                obj = obj[key]
                break
        else:
            return None
    if not isinstance(obj, list):
        return None
    out = [x for x in obj if isinstance(x, dict) and isinstance(x.get("skill"), str)]
    return out if out else None


def parse_skill_action(text):
    """Extract one skill-call JSON object from a tiny model's output."""
    if not text:
        return None
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    candidates = [t]
    i, j = t.find("{"), t.rfind("}")
    if i != -1 and j > i:
        candidates.append(t[i:j + 1])
    for c in candidates:
        try:
            obj = json.loads(c)
            if isinstance(obj, list) and len(obj) == 1:
                obj = obj[0]
            if isinstance(obj, dict):
                if "skill" not in obj:
                    alt = obj.get("action") or obj.get("tool") or obj.get("name")
                    if isinstance(alt, str):
                        obj["skill"] = alt
                if isinstance(obj.get("skill"), str):
                    return obj
        except Exception:
            pass
    return None


_ALIASES = {
    "search_notes": ("search", {"kind": "notes"}),
    "search_note": ("search", {"kind": "notes"}),
    "search_accounts": ("search", {"kind": "accounts"}),
    "search_users": ("search", {"kind": "accounts"}),
    "search_user": ("search", {"kind": "accounts"}),
    "expand_more": ("expand_results", {}),
    "expand": ("expand_results", {}),
    "add_to_shortlist": ("add_top_results_to_shortlist", {}),
    "add_top_account": ("add_top_account_in_new_tab_to_shortlist", {}),
    "read_visual": ("read_visual_topic", {}),
    "read_chart": ("read_visual_topic", {}),
    "save": ("save_draft", {}),
    "resume_draft": ("resume_first_draft", {}),
    "confirm_publish": ("publish", {}),
    "finish": ("done", {}),
    "stop": ("done", {}),
}


def canonical_skill(obj):
    """Return (skill_name, flat_args) with common aliases/nested args unfolded."""
    a = dict(obj)
    for wrap in ("arguments", "args", "parameters", "params", "input"):
        nested = a.get(wrap)
        if isinstance(nested, str):
            try:
                nested = json.loads(nested)
            except Exception:
                nested = None
        if isinstance(nested, dict):
            for k, v in nested.items():
                a.setdefault(k, v)
    raw = str(a.get("skill") or a.get("action") or a.get("tool") or "").strip().lower()
    raw = raw.replace("xhs_", "").replace("-", "_")
    if raw in _ALIASES:
        name, forced = _ALIASES[raw]
        for k, v in forced.items():
            a.setdefault(k, v)
        return name, a
    return raw, a


def _as_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    return str(value or "").strip().lower() in ("1", "true", "yes", "y", "是", "展开")


def _as_kind(value):
    s = str(value or "").strip().lower()
    if s in ("notes", "note", "笔记"):
        return "notes"
    if s in ("accounts", "account", "users", "user", "用户", "账号", "账户"):
        return "accounts"
    return "notes"


def _as_tags(value):
    if value is None:
        return []
    if isinstance(value, str):
        parts = re.split(r"[,，、;；]+", value)
        return [p.strip().lstrip("#") for p in parts if p.strip()]
    if isinstance(value, (list, tuple)):
        return [str(x).strip().lstrip("#") for x in value if str(x).strip()]
    return [str(value)]


def _resolve_path(value):
    if not value:
        return value
    p = Path(str(value))
    candidates = [p, PROJECT_ROOT / p, PROJECT_ROOT / "benchmark" / "fixtures" / p.name]
    for c in candidates:
        try:
            if c.exists():
                return str(c)
        except OSError:
            continue
    return str(value)


class SkillCallError(RuntimeError):
    pass


def execute_skill(skills, obj):
    """Dispatch one parsed skill JSON to XhsSkills and return a small result."""
    name, a = canonical_skill(obj)
    if name == "search":
        keyword = a.get("keyword") or a.get("query") or a.get("q") or a.get("text")
        if not keyword:
            raise SkillCallError("search 缺少 keyword")
        kind = _as_kind(a.get("kind") or a.get("type") or a.get("scope"))
        expand = _as_bool(a.get("expand"))
        skills.search(str(keyword), kind=kind, expand=expand)
        return {"ok": True, "skill": "search", "keyword": str(keyword), "kind": kind,
                "expand": expand}
    if name == "expand_results":
        skills.expand_results()
        return {"ok": True, "skill": "expand_results"}
    if name == "add_top_results_to_shortlist":
        count = int(a.get("count") or a.get("n") or 1)
        skills.add_top_results_to_shortlist(max(1, count))
        return {"ok": True, "skill": name, "count": count}
    if name == "add_top_account_in_new_tab_to_shortlist":
        index = int(a.get("index") or 0)
        skills.add_top_account_in_new_tab_to_shortlist(index)
        return {"ok": True, "skill": name, "index": index}
    if name == "read_visual_topic":
        topic = skills.read_visual_topic()
        return {"ok": True, "skill": name, "top_topic": topic}
    if name in ("upload_cover", "upload_file", "browse_file"):
        path = a.get("path") or a.get("file") or a.get("file_name") or a.get("cover")
        if not path:
            raise SkillCallError("upload_cover 缺少 path")
        resolved = _resolve_path(path)
        if not Path(str(resolved)).exists():
            raise SkillCallError("upload_cover 文件不存在：" + str(path))
        skills.upload_cover(str(resolved))
        return {"ok": True, "skill": "upload_cover", "path": str(path)}
    if name == "compose":
        title = str(a.get("title") or "").strip()
        if not title:
            raise SkillCallError("compose 缺少 title")
        body = a.get("body")
        if body is None:
            body = a.get("text") or ""
        tags = _as_tags(a.get("tags") or a.get("tag") or a.get("topics"))
        cover_raw = a.get("cover") or a.get("cover_path")
        cover = _resolve_path(cover_raw) if cover_raw else None
        if cover and not Path(str(cover)).exists():
            # Tiny models often fill optional fields with placeholders such as
            # "未选择封面" / "none". Treat them as "no cover", not a file error.
            cover = None
        body_file = a.get("body_file") or a.get("file")
        if body_file:
            body_file = _resolve_path(body_file)
        skills.compose(title, str(body), tags=tags, cover=cover, body_file=body_file)
        return {"ok": True, "skill": name, "title": title, "tags": tags,
                "has_cover": bool(cover), "has_body_file": bool(body_file)}
    if name == "save_draft":
        skills.save_draft()
        return {"ok": True, "skill": name}
    if name == "publish":
        skills.publish()
        return {"ok": True, "skill": name}
    if name == "resume_first_draft":
        skills.resume_first_draft()
        return {"ok": True, "skill": name}
    if name == "fill_field":
        field = a.get("name") or a.get("field")
        text = a.get("text")
        if not field or text is None:
            raise SkillCallError("fill_field 需要 name 和 text")
        skills.fill_field(str(field), str(text))
        return {"ok": True, "skill": name, "name": str(field)}
    if name == "click_button":
        button = a.get("name") or a.get("button")
        if not button:
            raise SkillCallError("click_button 缺少 name")
        skills.click_button(str(button))
        return {"ok": True, "skill": name, "name": str(button)}
    if name == "refresh_qr":
        skills.refresh_qr()
        return {"ok": True, "skill": name}
    if name == "human_takeover":
        skills.human_takeover()
        return {"ok": True, "skill": name}
    if name == "dismiss_popup":
        clicked = skills.dismiss_popup()
        return {"ok": True, "skill": name, "clicked": clicked}
    raise SkillCallError("未知技能：" + name)
