"""Deterministic skill plans for the held-out generalization tasks.

These are only solvability/ceiling checks. They are NOT an LLM result and are
never imported by the LLM planner. The held-out instructions were written
without tuning the prompt on them; keep it that way.
"""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "benchmark" / "fixtures"


def h01(s):
    s.search("效率", kind="accounts")
    s.add_top_results_to_shortlist(1)


def h02(s):
    topic = s.read_visual_topic()
    s.compose(
        "热词草稿复盘",
        "把本周增长最快的话题整理成选题。",
        tags=[topic],
    )
    s.save_draft()


def h03(s):
    s.resume_first_draft()
    s.fill_field("正文", "已更新：只保留真正常用的 AI 工具。")
    s.save_draft()


def h04(s):
    s.compose(
        "效率工具复盘",
        "这周只保留真正在用的工具。",
        tags=("AI工具", "效率"),
        cover=FIXTURES / "cover.png",
    )
    s.publish()


def h05(s):
    s.fill_field("正文", "这是一次输入校验测试。")
    s.click_button("发布")
    if "请填写标题" not in s.d.page.inner_text("body"):
        raise AssertionError("expected title validation message")
    s.fill_field("标题", "校验测试笔记")
    s.publish()


def h06(s):
    s.search("AI工具", kind="accounts", expand=True)
    s.add_top_results_to_shortlist(2)


def h07(s):
    s.search("DeepSeek", kind="notes")


PLANS = {
    "H01": h01, "H02": h02, "H03": h03, "H04": h04,
    "H05": h05, "H06": h06, "H07": h07,
}

START = {
    "H01": "/?scenario=base#/search",
    "H02": "/?scenario=base#/dashboard",
    "H03": "/?scenario=draft#/notes",
    "H04": "/?scenario=base#/compose",
    "H05": "/?scenario=base#/compose",
    "H06": "/?scenario=base#/search",
    "H07": "/?scenario=base#/search",
}
