"""Automatic checks for the XHS-UseBench sandbox tasks.

The checks operate on the state returned by `window.__xhs.getState()` in the
sandbox page. This makes the success criteria deterministic and independent
of how the agent reached the state (DOM actions, CDP, screenshot-click loop).
"""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parent
FIXTURE_DIR = ROOT / "fixtures"


class CheckResult(dict):
    """A JSON-serialisable result: passed + detail."""

    def __init__(self, passed: bool, detail: str, evidence=None):
        super().__init__(task_id="", passed=bool(passed), detail=detail, evidence=evidence or {})


def _mine(state):
    return [n for n in state.get("notes", []) if n.get("authorId") == "me"]


def _has_human(state, event_type):
    return any(e.get("type") == event_type for e in state.get("humanEvents", []))


def _search_accounts(state, query):
    q = str(query or "").strip().lower()
    rows = [
        a for a in state.get("accounts", [])
        if q and q in (a.get("name", "") + " " + a.get("category", "") + " " + a.get("bio", "")).lower()
    ]
    return sorted(rows, key=lambda a: -int(a.get("followers") or 0))


def _mine_note(state, title):
    return next((n for n in _mine(state) if str(n.get("title", "")).strip() == title), None)


def _draft(state, title):
    return next((d for d in state.get("drafts", []) if str(d.get("title", "")).strip() == title), None)


def _norm_text(value):
    return str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()


def evaluate(task_id: str, state: dict) -> CheckResult:
    """Evaluate one task on a state snapshot. Never raises for a simple miss."""
    try:
        passed = False
        detail = ""
        evidence = {}
        flags = state.get("flags", {})
        last = state.get("lastSearch") or {}

        if task_id == "T01":
            passed = bool(state.get("loggedIn")) and _has_human(state, "qr_login")
            detail = "loggedIn 且 humanEvents 含 qr_login"
        elif task_id == "T02":
            passed = (bool(state.get("loggedIn")) and _has_human(state, "qr_login")
                      and int(flags.get("qrRefreshCount") or 0) >= 1)
            detail = "登录成功、扫码确认、至少刷新过一次二维码"
            evidence = {"qrRefreshCount": flags.get("qrRefreshCount")}
        elif task_id == "T03":
            passed = bool(flags.get("dashboardPopupDismissed"))
            detail = "dashboardPopupDismissed == true"
        elif task_id == "T04":
            passed = last.get("query") == "AI工具" and last.get("type") == "notes"
            detail = "lastSearch: AI工具 / notes"
            evidence = {"lastSearch": last}
        elif task_id == "T05":
            count = len(_search_accounts(state, "AI工具"))
            passed = (last.get("query") == "AI工具" and last.get("type") == "accounts"
                      and bool(flags.get("searchExpanded")) and count == 7)
            detail = "用户搜索已展开，AI工具 匹配 7 个用户"
            evidence = {"accounts_matched": count, "expanded": flags.get("searchExpanded")}
        elif task_id == "T06":
            expected = [a["id"] for a in _search_accounts(state, "AI工具")
                        if int(a.get("followers") or 0) >= 10000][:3]
            actual = state.get("shortlist", [])
            passed = len(actual) == 3 and set(actual) == set(expected)
            detail = "调研清单恰为 AI工具 用户中粉丝 >=1 万的前 3 名"
            evidence = {"expected": expected, "actual": actual}
        elif task_id == "T07":
            new_tab = any(e.get("type") == "new_tab_opened" and e.get("accountId") == "a1"
                          for e in state.get("events", []))
            passed = "a1" in state.get("shortlist", []) and new_tab
            detail = "a1 加入调研清单，且记录了新标签页打开"
            evidence = {"shortlist": state.get("shortlist", []), "new_tab": new_tab}
        elif task_id == "T08":
            n = _mine_note(state, "本周热词观察")
            passed = bool(n) and [t.strip() for t in n.get("tags", [])] == ["AI自动化"]
            detail = "发布《本周热词观察》，唯一标签为 AI自动化"
            evidence = {"note_tags": n.get("tags") if n else None}
        elif task_id == "T09":
            d = _draft(state, "AI工具提效笔记")
            passed = (bool(d) and _norm_text(d.get("body")) == "用AI工具整理选题，一条流程搞定。"
                      and "AI工具" in d.get("tags", []) and not _mine(state))
            detail = "草稿字段正确，且没有发布"
            evidence = {"draft": d, "mine_count": len(_mine(state))}
        elif task_id == "T10":
            n = _mine_note(state, "我的AI工具清单（草稿）")
            passed = (bool(n) and not state.get("drafts")
                      and state.get("lastPublishedId") == (n.get("id") if n else None))
            detail = "草稿已发布并从草稿箱移除"
            evidence = {"draft_count": len(state.get("drafts", [])), "lastPublishedId": state.get("lastPublishedId")}
        elif task_id == "T11":
            validation_ok = any(e.get("type") == "validation_error"
                                and "title" in (e.get("fields") or [])
                                for e in state.get("events", []))
            n = _mine_note(state, "补上标题")
            passed = validation_ok and bool(n) and "只有正文的测试内容" in (n.get("body") or "")
            detail = "触发过空标题校验，随后成功发布修正后的笔记"
            evidence = {"validation_ok": validation_ok, "title": n.get("title") if n else None}
        elif task_id == "T12":
            d = _draft(state, "富文本测试")
            body = _norm_text(d.get("body")) if d else ""
            passed = (bool(d) and "第一行：AI工具提效" in body and "第二行：已完成😀" in body
                      and "\n" in body and not _mine(state))
            detail = "草稿正文保留两行、换行符和 emoji，且没有发布"
            evidence = {"body_repr": repr(body), "mine_count": len(_mine(state))}
        elif task_id == "T13":
            n = _mine_note(state, "带封面的笔记")
            passed = bool(n) and n.get("cover") == "cover.png"
            detail = "《带封面的笔记》已发布且 cover == cover.png"
            evidence = {"cover": n.get("cover") if n else None}
        elif task_id == "T14":
            n = _mine_note(state, "三个话题的笔记")
            passed = bool(n) and set(n.get("tags", [])) == {"AI工具", "自媒体", "效率"} and len(n.get("tags", [])) == 3
            detail = "《三个话题的笔记》标签集合为三指定话题"
            evidence = {"tags": n.get("tags") if n else None}
        elif task_id == "T15":
            passed = (last.get("query") == "AI自动化" and last.get("type") == "notes"
                      and _has_human(state, "captcha"))
            detail = "人工完成验证码后，AI自动化 笔记搜索成功"
            evidence = {"lastSearch": last, "humanEvents": state.get("humanEvents")}
        elif task_id == "T16":
            passed = (bool(flags.get("searchPopupDismissed"))
                      and last.get("query") == "AI工具" and last.get("type") == "accounts")
            detail = "关闭筛选提示，并完成 AI工具 用户搜索"
        elif task_id == "T17":
            d = _draft(state, "本地笔记导入")
            expected = _norm_text((FIXTURE_DIR / "note.txt").read_text(encoding="utf-8"))
            passed = bool(d) and _norm_text(d.get("body")) == expected and not _mine(state)
            detail = "草稿正文与 fixtures/note.txt 全文一致，且没有发布"
            evidence = {"draft_body_repr": repr(_norm_text(d.get("body"))) if d else None}
        elif task_id == "T18":
            n = _mine_note(state, "发布验证")
            passed = bool(n) and state.get("lastPublishedId") == (n.get("id") if n else None)
            detail = "《发布验证》已发布且 lastPublishedId 指向它"
            evidence = {"lastPublishedId": state.get("lastPublishedId")}
        elif task_id == "H01":
            expected = [a["id"] for a in _search_accounts(state, "效率")][:1]
            actual = state.get("shortlist", [])
            passed = bool(expected) and len(actual) == 1 and set(actual) == set(expected)
            detail = "调研清单恰为「效率」匹配用户中粉丝数最高的账号"
            evidence = {"expected": expected, "actual": actual}
        elif task_id == "H02":
            d = _draft(state, "热词草稿复盘")
            passed = (bool(d) and _norm_text(d.get("body")) == "把本周增长最快的话题整理成选题。"
                      and [t.strip() for t in d.get("tags", [])] == ["AI自动化"]
                      and not _mine(state))
            detail = "热词草稿字段正确，唯一标签为 AI自动化，且没有发布"
            evidence = {"draft": d, "mine_count": len(_mine(state))}
        elif task_id == "H03":
            d = _draft(state, "我的AI工具清单（草稿）")
            passed = (bool(d)
                      and _norm_text(d.get("body")) == "已更新：只保留真正常用的 AI 工具。"
                      and len(state.get("drafts", [])) == 1 and not _mine(state))
            detail = "已有草稿的正文已更新、仍为草稿，且没有发布"
            evidence = {"draft_body_repr": repr(_norm_text(d.get("body"))) if d else None,
                        "draft_count": len(state.get("drafts", [])), "mine_count": len(_mine(state))}
        elif task_id == "H04":
            n = _mine_note(state, "效率工具复盘")
            tags = [t.strip() for t in (n.get("tags", []) if n else [])]
            passed = (bool(n) and _norm_text(n.get("body")) == "这周只保留真正在用的工具。"
                      and len(tags) == 2 and set(tags) == {"AI工具", "效率"}
                      and n.get("cover") == "cover.png"
                      and state.get("lastPublishedId") == (n.get("id") if n else None))
            detail = "《效率工具复盘》正文、标签、封面与发布记录均正确"
            evidence = {"note": n}
        elif task_id == "H05":
            validation_ok = any(e.get("type") == "validation_error"
                                and "title" in (e.get("fields") or [])
                                for e in state.get("events", []))
            n = _mine_note(state, "校验测试笔记")
            passed = validation_ok and bool(n) and "这是一次输入校验测试。" in (n.get("body") or "")
            detail = "触发过空标题校验，随后成功发布修正后的笔记"
            evidence = {"validation_ok": validation_ok, "title": n.get("title") if n else None}
        elif task_id == "H06":
            expected = [a["id"] for a in _search_accounts(state, "AI工具")][:2]
            actual = state.get("shortlist", [])
            passed = (last.get("query") == "AI工具" and last.get("type") == "accounts"
                      and bool(flags.get("searchExpanded"))
                      and len(actual) == 2 and set(actual) == set(expected))
            detail = "用户结果已展开，调研清单恰为 AI工具 匹配用户中粉丝前 2 名"
            evidence = {"expected": expected, "actual": actual,
                        "expanded": flags.get("searchExpanded")}
        elif task_id == "H07":
            passed = last.get("query") == "DeepSeek" and last.get("type") == "notes"
            detail = "lastSearch: DeepSeek / notes"
            evidence = {"lastSearch": last}
        else:
            return CheckResult(False, f"unknown task id: {task_id}")

        return CheckResult(passed, detail, evidence)
    except Exception as exc:  # evaluator must not crash the runner
        return CheckResult(False, f"evaluator error: {type(exc).__name__}: {exc}")


def evaluate_many(task_ids, state):
    return [dict(evaluate(t, state), task_id=t) for t in task_ids]
