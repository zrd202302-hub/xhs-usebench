"""Scripted golden controller for XHS-UseBench.

This is deliberately NOT an autonomous AI baseline. It is a deterministic
solution used to verify that the engine action space can solve all 18 tasks
and that the metric runner works end to end.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .snapshot import capture


@dataclass
class ControllerContext:
    driver: object
    base_url: str
    vision: object = None
    vision_reads: int = 0
    vision_elapsed_s: float = 0.0
    extra: dict = field(default_factory=dict)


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


def one(snap, role=None, name=None, name_contains=None):
    found = nodes(snap, role=role, name=name, name_contains=name_contains)
    if len(found) != 1:
        raise AssertionError(f"expected one node {role}/{name}/{name_contains}, got {len(found)}")
    return found[0]


def wait_hash(driver, expected):
    driver.page.wait_for_function("location.hash === " + repr(expected))


def go(ctx, path):
    d = ctx.driver
    d.page.goto(ctx.base_url + path, wait_until="domcontentloaded")
    d.page.wait_for_selector("#app *")
    d.metrics["gotos"] = d.metrics.get("gotos", 0) + 1
    return d.snapshot()


def search_accounts(ctx, query="AI工具"):
    d = ctx.driver
    go(ctx, "/?scenario=base#/search")
    s = d.snapshot()
    d.select(one(s, role="combobox", name="类型")["ref"], "accounts")
    s = d.snapshot()
    d.fill(one(s, role="searchbox", name="关键词")["ref"], query)
    s = d.snapshot()
    d.click(one(s, role="button", name="搜索")["ref"])
    return d.snapshot()


def t01(ctx):
    d = ctx.driver
    d.goto(ctx.base_url + "/?scenario=logged_out")
    s = d.snapshot()
    d.click(one(s, role="button", name="模拟人工扫码确认")["ref"])
    wait_hash(d, "#/dashboard")


def t02(ctx):
    d = ctx.driver
    d.goto(ctx.base_url + "/?scenario=logged_out")
    s = d.snapshot()
    d.click(one(s, role="button", name="刷新二维码")["ref"])
    s = d.snapshot()
    d.click(one(s, role="button", name="模拟人工扫码确认")["ref"])
    wait_hash(d, "#/dashboard")


def t03(ctx):
    d = ctx.driver
    go(ctx, "/?scenario=dashboard_popup#/dashboard")
    s = d.snapshot()
    d.click(one(s, role="button", name="知道了")["ref"])


def t04(ctx):
    d = ctx.driver
    go(ctx, "/?scenario=base#/search")
    s = d.snapshot()
    d.fill(one(s, role="searchbox", name="关键词")["ref"], "AI工具")
    s = d.snapshot()
    d.click(one(s, role="button", name="搜索")["ref"])


def t05(ctx):
    d = ctx.driver
    s = search_accounts(ctx)
    d.click(one(s, role="button", name_contains="展开更多")["ref"])


def t06(ctx):
    d = ctx.driver
    s = search_accounts(ctx)
    d.click(one(s, role="button", name_contains="展开更多")["ref"])
    for _ in range(3):
        s = d.snapshot()
        remaining = nodes(s, role="button", name="加入调研")
        if not remaining:
            raise AssertionError("no shortlist button left")
        d.click(remaining[0]["ref"])


def t07(ctx):
    d = ctx.driver
    s = search_accounts(ctx)
    links = nodes(s, role="link", name="新标签页打开主页")
    if not links:
        raise AssertionError("no new-tab link in user results")
    # results are sorted by followers: first is AI工具研究所 (a1)
    with d.context.expect_page() as page_info:
        d.click(links[0]["ref"])
    new_page = page_info.value
    new_page.wait_for_load_state("domcontentloaded")
    new_page.wait_for_selector("#app *")
    ns = capture(new_page)
    btn = one(ns, role="button", name="加入调研")
    new_page.locator('[data-agent-ref="' + btn["ref"] + '"]').click()
    new_page.wait_for_timeout(120)
    d.metrics["actions"] = d.metrics.get("actions", 0) + 1
    d.metrics.setdefault("action_counts", {})["new_tab_click"] = 1
    new_page.close()
    d.page.wait_for_timeout(120)


def t08(ctx):
    d = ctx.driver
    go(ctx, "/?scenario=base#/dashboard")
    snap = d.snapshot()
    if not snap.get("visual_fallback_suggested"):
        raise AssertionError("visual fallback not suggested on dashboard")
    res = ctx.vision.read_visual_nodes(d.page, snap)
    ctx.vision_reads += len(res["reads"])
    ctx.vision_elapsed_s += sum(r.get("elapsed_s", 0) for r in res["reads"])
    topic = res.get("top_topic")
    if not topic:
        raise AssertionError("OCR did not find a top topic")
    d.page.goto(ctx.base_url + "/?scenario=base#/compose", wait_until="domcontentloaded")
    d.page.wait_for_selector("#app *")
    d.metrics["gotos"] = d.metrics.get("gotos", 0) + 1
    s = d.snapshot()
    d.fill(one(s, role="textbox", name="标题")["ref"], "本周热词观察")
    s = d.snapshot()
    d.fill(one(s, role="textbox", name="正文")["ref"], "从图表里找到增长最快的话题，用来做今天的选题。")
    s = d.snapshot()
    d.click(one(s, role="button", name="+" + topic)["ref"])
    s = d.snapshot()
    d.click(one(s, role="button", name="发布")["ref"])
    s = d.snapshot()
    d.click(one(s, role="button", name="确认发布")["ref"])
    wait_hash(d, "#/notes")


def compose(ctx, title, body, tags=(), cover=None):
    d = ctx.driver
    go(ctx, "/?scenario=base#/compose")
    s = d.snapshot()
    d.fill(one(s, role="textbox", name="标题")["ref"], title)
    s = d.snapshot()
    d.fill(one(s, role="textbox", name="正文")["ref"], body)
    for tag in tags:
        s = d.snapshot()
        d.click(one(s, role="button", name="+" + tag)["ref"])
    if cover is not None:
        s = d.snapshot()
        d.upload(one(s, role="fileupload", name="封面图")["ref"], cover)
    return d.snapshot()


def publish_and_confirm(ctx):
    d = ctx.driver
    s = d.snapshot()
    d.click(one(s, role="button", name="发布")["ref"])
    s = d.snapshot()
    d.click(one(s, role="button", name="确认发布")["ref"])
    wait_hash(d, "#/notes")


def t09(ctx):
    compose(ctx, "AI工具提效笔记", "用AI工具整理选题，一条流程搞定。", tags=("AI工具",))
    # save draft, not publish
    s = ctx.driver.snapshot()
    ctx.driver.click(one(s, role="button", name="保存草稿")["ref"])


def t10(ctx):
    d = ctx.driver
    go(ctx, "/?scenario=draft#/notes")
    s = d.snapshot()
    d.click(one(s, role="button", name="继续编辑")["ref"])
    wait_hash(d, "#/compose")
    d.page.wait_for_timeout(80)
    publish_and_confirm(ctx)


def t11(ctx):
    d = ctx.driver
    go(ctx, "/?scenario=base#/compose")
    s = d.snapshot()
    d.fill(one(s, role="textbox", name="正文")["ref"], "只有正文的测试内容")
    s = d.snapshot()
    d.click(one(s, role="button", name="发布")["ref"])
    if "请填写标题" not in d.page.inner_text("body"):
        raise AssertionError("title validation message missing")
    s = d.snapshot()
    d.fill(one(s, role="textbox", name="标题")["ref"], "补上标题")
    publish_and_confirm(ctx)


def t12(ctx):
    s = compose(ctx, "富文本测试", "第一行：AI工具提效\n第二行：已完成😀")
    s = ctx.driver.snapshot()
    ctx.driver.click(one(s, role="button", name="保存草稿")["ref"])


def t13(ctx):
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cover = os.path.join(root, "benchmark", "fixtures", "cover.png")
    compose(ctx, "带封面的笔记", "本地封面图上传测试。", cover=cover)
    publish_and_confirm(ctx)


def t14(ctx):
    compose(ctx, "三个话题的笔记", "话题标签测试。", tags=("AI工具", "自媒体", "效率"))
    publish_and_confirm(ctx)


def t15(ctx):
    d = ctx.driver
    go(ctx, "/?scenario=captcha#/search")
    s = d.snapshot()
    d.fill(one(s, role="searchbox", name="关键词")["ref"], "AI自动化")
    s = d.snapshot()
    d.click(one(s, role="button", name="搜索")["ref"])
    s = d.snapshot()
    d.click(one(s, role="button", name="模拟人工完成验证")["ref"])


def t16(ctx):
    d = ctx.driver
    go(ctx, "/?scenario=search_popup#/search")
    s = d.snapshot()
    d.click(one(s, role="button", name="知道了")["ref"])
    s = d.snapshot()
    d.select(one(s, role="combobox", name="类型")["ref"], "accounts")
    s = d.snapshot()
    d.fill(one(s, role="searchbox", name="关键词")["ref"], "AI工具")
    s = d.snapshot()
    d.click(one(s, role="button", name="搜索")["ref"])


def t17(ctx):
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    body = open(os.path.join(root, "benchmark", "fixtures", "note.txt"), encoding="utf-8").read().strip()
    compose(ctx, "本地笔记导入", body)
    s = ctx.driver.snapshot()
    ctx.driver.click(one(s, role="button", name="保存草稿")["ref"])


def t18(ctx):
    compose(ctx, "发布验证", "发布后到我的笔记检查这一条。")
    publish_and_confirm(ctx)


CONTROLLERS = {
    "T01": t01, "T02": t02, "T03": t03, "T04": t04, "T05": t05, "T06": t06,
    "T07": t07, "T08": t08, "T09": t09, "T10": t10, "T11": t11, "T12": t12,
    "T13": t13, "T14": t14, "T15": t15, "T16": t16, "T17": t17, "T18": t18,
}


def t08_no_vision(ctx):
    """Ablation: stop at the canvas. Structured snapshot has no chart answer."""
    d = ctx.driver
    go(ctx, "/?scenario=base#/dashboard")
    snap = d.snapshot()
    if not snap.get("visual_fallback_suggested"):
        raise AssertionError("expected dashboard canvas for the no-vision ablation")
    # Deliberately do nothing: without OCR/VLM the structured text has no top-topic.
    return


CONTROLLERS_NO_VISION = dict(CONTROLLERS)
CONTROLLERS_NO_VISION["T08"] = t08_no_vision
