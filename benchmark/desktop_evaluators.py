"""Automatic state-file checks for the two native desktop smoke tasks."""

from __future__ import annotations


def evaluate_desktop(task_id, state):
    """Return a CheckResult-like dict for one desktop task state."""
    if not isinstance(state, dict):
        return {"task_id": task_id, "passed": False, "detail": "missing state file"}
    expected = {
        "D01": {"title": "桌面便签测试", "body": "从桌面窗口写入状态文件。", "autoSave": False},
        "D02": {"title": "自动保存开关", "body": "测试原生复选框", "autoSave": True},
    }.get(task_id)
    if expected is None:
        return {"task_id": task_id, "passed": False, "detail": "unknown desktop task"}
    passed = (
        state.get("saved") is True
        and state.get("title") == expected["title"]
        and state.get("body") == expected["body"]
        and state.get("autoSave") is expected["autoSave"]
    )
    detail = (
        f"title={state.get('title')!r}, body={state.get('body')!r}, "
        f"autoSave={state.get('autoSave')!r}, saved={state.get('saved')!r}"
    )
    return {"task_id": task_id, "passed": bool(passed), "detail": detail}
