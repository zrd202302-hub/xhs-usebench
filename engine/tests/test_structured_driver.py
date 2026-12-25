"""Use only structured snapshots + ref actions to complete several sandbox tasks.

No data-testid selectors are used. This is the "structured first" half of the
hybrid engine and acts as an engine self-test.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmark"))
sys.path.insert(0, str(ROOT / "benchmark" / "tests"))

from engine.driver import StructuredDriver  # noqa: E402
from evaluators import evaluate  # noqa: E402
from smoke_test import FIXTURES, start_server  # noqa: E402


def nodes(snap, role=None, name=None, name_contains=None):
    out = []
    for n in snap.get("nodes", []):
        if role and n.get("role") != role:
            continue
        if name is not None and n.get("name") != name:
            continue
        if name_contains is not None and name_contains not in n.get("name", ""):
            continue
        out.append(n)
    return out


def must_one(snap, role=None, name=None, name_contains=None):
    found = nodes(snap, role=role, name=name, name_contains=name_contains)
    if len(found) != 1:
        raise AssertionError(f"expected 1 node for {role}/{name}/{name_contains}, got {len(found)}")
    return found[0]


def check(d, task_id):
    r = evaluate(task_id, d.state())
    if not r["passed"]:
        raise AssertionError(f"{task_id} failed: {r}")
    print("PASS", task_id, "-", r["detail"])


def main():
    server, base = start_server()
    try:
        with StructuredDriver(headless=True) as d:
            # T01: login with snapshot only
            d.goto(base + "/?scenario=logged_out")
            snap = d.snapshot()
            login_btn = must_one(snap, role="button", name="模拟人工扫码确认")
            d.click(login_btn["ref"])
            d.page.wait_for_function("location.hash === '#/dashboard'")
            check(d, "T01")

            # T04 + T05: search by snapshot, switch type, expand
            d.goto(base + "/?scenario=base#/search")
            snap = d.snapshot()
            search_box = must_one(snap, role="searchbox", name="关键词")
            d.fill(search_box["ref"], "AI工具")
            snap = d.snapshot()
            combo = must_one(snap, role="combobox", name="类型")
            d.select(combo["ref"], "accounts")
            snap = d.snapshot()
            search_btn = must_one(snap, role="button", name="搜索")
            d.click(search_btn["ref"])
            snap = d.snapshot()
            assert any("AI工具研究所" in n.get("name", "") for n in nodes(snap, role="link"))
            assert len(nodes(snap, role="button", name="加入调研")) == 5
            expand = must_one(snap, role="button", name_contains="展开更多")
            d.click(expand["ref"])
            snap = d.snapshot()
            assert len(nodes(snap, role="button", name="加入调研")) == 7
            check(d, "T05")

            # T06: add the first three "加入调研" buttons in the sorted list
            for _ in range(3):
                snap = d.snapshot()
                remaining = nodes(snap, role="button", name="加入调研")
                assert remaining, "no shortlist button left"
                d.click(remaining[0]["ref"])
            check(d, "T06")

            # T09: compose with snapshot refs
            d.goto(base + "/?scenario=base#/compose")
            snap = d.snapshot()
            title = must_one(snap, role="textbox", name="标题")
            body = must_one(snap, role="textbox", name="正文")
            d.fill(title["ref"], "AI工具提效笔记")
            d.fill(body["ref"], "用AI工具整理选题，一条流程搞定。")
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="+AI工具")["ref"])
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="保存草稿")["ref"])
            check(d, "T09")

            # T11: empty title -> error -> fix -> publish
            d.goto(base + "/?scenario=base#/compose")
            snap = d.snapshot()
            d.fill(must_one(snap, role="textbox", name="正文")["ref"], "只有正文的测试内容")
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="发布")["ref"])
            assert "请填写标题" in d.page.inner_text("body")
            snap = d.snapshot()
            d.fill(must_one(snap, role="textbox", name="标题")["ref"], "补上标题")
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="发布")["ref"])
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="确认发布")["ref"])
            d.page.wait_for_function("location.hash === '#/notes'")
            check(d, "T11")

            # T13: upload local file through the snapshot's fileupload node
            d.goto(base + "/?scenario=base#/compose")
            snap = d.snapshot()
            d.fill(must_one(snap, role="textbox", name="标题")["ref"], "带封面的笔记")
            snap = d.snapshot()
            d.fill(must_one(snap, role="textbox", name="正文")["ref"], "本地封面图上传测试。")
            snap = d.snapshot()
            d.upload(must_one(snap, role="fileupload", name="封面图")["ref"], FIXTURES / "cover.png")
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="发布")["ref"])
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="确认发布")["ref"])
            d.page.wait_for_function("location.hash === '#/notes'")
            check(d, "T13")

            # T14: suggestion chips via snapshot, then publish
            d.goto(base + "/?scenario=base#/compose")
            snap = d.snapshot()
            d.fill(must_one(snap, role="textbox", name="标题")["ref"], "三个话题的笔记")
            snap = d.snapshot()
            d.fill(must_one(snap, role="textbox", name="正文")["ref"], "话题标签测试。")
            for tag in ("AI工具", "自媒体", "效率"):
                snap = d.snapshot()
                d.click(must_one(snap, role="button", name="+" + tag)["ref"])
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="发布")["ref"])
            snap = d.snapshot()
            d.click(must_one(snap, role="button", name="确认发布")["ref"])
            d.page.wait_for_function("location.hash === '#/notes'")
            check(d, "T14")

            # T08 visual-gap demonstration: canvas is opaque to structured snapshot.
            d.goto(base + "/?scenario=base#/dashboard")
            snap = d.snapshot()
            assert snap["has_canvas"] is True and snap["visual_fallback_suggested"] is True
            assert "AI自动化" not in snap["text"], "canvas answer must not leak into page text"
            canvas_nodes = [n for n in snap["nodes"] if n.get("visual")]
            assert canvas_nodes, "canvas node should be marked visual"
            print("PASS T08 visual gap - canvas has no structured answer, requires sparse vision")

            print("\nSTRUCTURED ENGINE SELF-TEST PASSED")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
