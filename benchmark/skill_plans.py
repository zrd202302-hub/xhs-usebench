"""Deterministic task plans written against the high-level skill layer.

These are NOT LLM results.  They verify that the semantic skill API is
sufficient to solve all 18 tasks and let us compare its action footprint with
the ref-level golden controller.
"""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "benchmark" / "fixtures"


def t01(s):
    s.human_takeover()


def t02(s):
    s.refresh_qr()
    s.human_takeover()


def t03(s):
    if not s.dismiss_popup():
        raise AssertionError("expected dashboard popup")


def t04(s):
    s.search("AI工具", kind="notes")


def t05(s):
    s.search("AI工具", kind="accounts", expand=True)


def t06(s):
    s.search("AI工具", kind="accounts", expand=True)
    s.add_top_results_to_shortlist(3)


def t07(s):
    s.search("AI工具", kind="accounts")
    s.add_top_account_in_new_tab_to_shortlist(0)


def t08(s):
    topic = s.read_visual_topic()
    s.compose(
        "本周热词观察",
        "从图表里找到增长最快的话题，用来做今天的选题。",
        tags=[topic],
    )
    s.publish()


def t09(s):
    s.compose(
        "AI工具提效笔记",
        "用AI工具整理选题，一条流程搞定。",
        tags=["AI工具"],
    )
    s.save_draft()


def t10(s):
    s.resume_first_draft()
    s.publish()


def t11(s):
    s.fill_field("正文", "只有正文的测试内容")
    s.click_button("发布")
    if "请填写标题" not in s.d.page.inner_text("body"):
        raise AssertionError("expected title validation message")
    s.fill_field("标题", "补上标题")
    s.publish()


def t12(s):
    s.compose("富文本测试", "第一行：AI工具提效\n第二行：已完成😀")
    s.save_draft()


def t13(s):
    s.compose(
        "带封面的笔记",
        "本地封面图上传测试。",
        cover=FIXTURES / "cover.png",
    )
    s.publish()


def t14(s):
    s.compose("三个话题的笔记", "话题标签测试。", tags=("AI工具", "自媒体", "效率"))
    s.publish()


def t15(s):
    s.search("AI自动化", kind="notes")
    s.human_takeover()


def t16(s):
    s.search("AI工具", kind="accounts")


def t17(s):
    body = (FIXTURES / "note.txt").read_text(encoding="utf-8").strip()
    s.compose("本地笔记导入", body)
    s.save_draft()


def t18(s):
    s.compose("发布验证", "发布后到我的笔记检查这一条。")
    s.publish()


PLANS = {
    "T01": t01, "T02": t02, "T03": t03, "T04": t04, "T05": t05, "T06": t06,
    "T07": t07, "T08": t08, "T09": t09, "T10": t10, "T11": t11, "T12": t12,
    "T13": t13, "T14": t14, "T15": t15, "T16": t16, "T17": t17, "T18": t18,
}


# Starting route for each task after the runner has loaded the scenario.
START = {
    "T01": "/?scenario=logged_out",
    "T02": "/?scenario=logged_out",
    "T03": "/?scenario=dashboard_popup#/dashboard",
    "T04": "/?scenario=base#/search",
    "T05": "/?scenario=base#/search",
    "T06": "/?scenario=base#/search",
    "T07": "/?scenario=base#/search",
    "T08": "/?scenario=base#/dashboard",
    "T09": "/?scenario=base#/compose",
    "T10": "/?scenario=draft#/notes",
    "T11": "/?scenario=base#/compose",
    "T12": "/?scenario=base#/compose",
    "T13": "/?scenario=base#/compose",
    "T14": "/?scenario=base#/compose",
    "T15": "/?scenario=captcha#/search",
    "T16": "/?scenario=search_popup#/search",
    "T17": "/?scenario=base#/compose",
    "T18": "/?scenario=base#/compose",
}
