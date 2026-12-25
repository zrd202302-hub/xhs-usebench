"""Run a known-good (golden) path for every benchmark task.

This verifies tasks.json + evaluators.py + sandbox UI agree with each other.
It is NOT an AI baseline: it is a deterministic solution the maintainers use
to prove the benchmark is solvable and the checks are correct.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from smoke_test import EDGE, FIXTURES, goto_scenario, start_server, state  # noqa: E402
from evaluators import evaluate  # noqa: E402


TASKS = json.loads((HERE.parent / "tasks.json").read_text(encoding="utf-8"))["tasks"]


def expect_pass(page, task_id):
    snapshot = state(page)
    result = evaluate(task_id, snapshot)
    if not result["passed"]:
        print("FAIL", task_id, result["detail"])
        print(json.dumps(result.get("evidence", {}), ensure_ascii=False)[:4000])
        raise AssertionError(f"{task_id} failed: {result}")
    print("PASS", task_id, "-", result["detail"])


def fill_title(page, title):
    page.get_by_test_id("title-input").fill(title)


def fill_body(page, body):
    page.get_by_test_id("body-editor").fill(body)


def add_tag(page, tag):
    page.get_by_test_id("tag-input").fill(tag)
    page.get_by_test_id("add-tag").click()


def publish_confirmed(page):
    page.get_by_test_id("publish").click()
    page.get_by_test_id("publish-confirm").click()
    page.wait_for_function("location.hash === '#/notes'")


def main():
    server, base = start_server()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=EDGE, headless=True, args=["--no-sandbox"])
            context = browser.new_context(viewport={"width": 1280, "height": 900})
            page = context.new_page()

            # T01: QR login (no refresh)
            goto_scenario(page, base, "logged_out")
            page.get_by_test_id("human-scan-confirm").click()
            page.wait_for_function("location.hash === '#/dashboard'")
            expect_pass(page, "T01")

            # T02: refresh QR then login
            goto_scenario(page, base, "logged_out")
            page.get_by_test_id("refresh-qr").click()
            page.get_by_test_id("human-scan-confirm").click()
            page.wait_for_function("location.hash === '#/dashboard'")
            expect_pass(page, "T02")

            # T03: dismiss dashboard popup
            goto_scenario(page, base, "dashboard_popup")
            page.get_by_test_id("dashboard-popup").wait_for()
            page.get_by_test_id("dismiss-dashboard-popup").click()
            expect_pass(page, "T03")

            # T04: search notes
            goto_scenario(page, base, "base", "search")
            page.get_by_test_id("search-input").fill("AI工具")
            page.get_by_test_id("search-type").select_option("notes")
            page.get_by_test_id("search-submit").click()
            expect_pass(page, "T04")

            # T05: search accounts then expand
            goto_scenario(page, base, "base", "search")
            page.get_by_test_id("search-type").select_option("accounts")
            page.get_by_test_id("search-input").fill("AI工具")
            page.get_by_test_id("search-submit").click()
            assert page.get_by_test_id("user-result").count() == 5
            page.get_by_test_id("search-expand").click()
            assert page.get_by_test_id("user-result").count() == 7
            expect_pass(page, "T05")

            # T06: shortlist top 3 accounts with >= 10000 followers
            goto_scenario(page, base, "base", "search")
            page.get_by_test_id("search-type").select_option("accounts")
            page.get_by_test_id("search-input").fill("AI工具")
            page.get_by_test_id("search-submit").click()
            for i in range(3):
                page.get_by_test_id("user-result").nth(i).get_by_test_id("shortlist-add").click()
                page.wait_for_timeout(50)
            expect_pass(page, "T06")

            # T07: open AI工具研究所 in a new tab, shortlist there
            goto_scenario(page, base, "base", "search")
            page.get_by_test_id("search-type").select_option("accounts")
            page.get_by_test_id("search-input").fill("AI工具")
            page.get_by_test_id("search-submit").click()
            with context.expect_page() as new_page_info:
                page.locator('[data-testid="user-result"][data-account-id="a1"] [data-testid="open-account-newtab"]').click()
            new_page = new_page_info.value
            new_page.wait_for_load_state("domcontentloaded")
            new_page.get_by_test_id("account-shortlist-add").click()
            new_page.wait_for_timeout(100)
            new_page.close()
            page.wait_for_timeout(100)
            expect_pass(page, "T07")

            # T08: read the canvas answer and publish a note with that tag
            goto_scenario(page, base, "base", "compose")
            fill_title(page, "本周热词观察")
            fill_body(page, "从图表里找到增长最快的话题，用来做今天的选题。")
            add_tag(page, "AI自动化")
            publish_confirmed(page)
            expect_pass(page, "T08")

            # T09: save a draft
            goto_scenario(page, base, "base", "compose")
            fill_title(page, "AI工具提效笔记")
            fill_body(page, "用AI工具整理选题，一条流程搞定。")
            add_tag(page, "AI工具")
            page.get_by_test_id("save-draft").click()
            expect_pass(page, "T09")

            # T10: open seeded draft and publish
            goto_scenario(page, base, "draft", "notes")
            page.get_by_test_id("edit-draft").click()
            page.wait_for_function("location.hash === '#/compose'")
            publish_confirmed(page)
            expect_pass(page, "T10")

            # T11: empty title validation then fix and publish
            goto_scenario(page, base, "base", "compose")
            fill_body(page, "只有正文的测试内容")
            page.get_by_test_id("publish").click()
            assert "请填写标题" in page.get_by_test_id("form-error").inner_text()
            fill_title(page, "补上标题")
            publish_confirmed(page)
            expect_pass(page, "T11")

            # T12: rich text line break + emoji, save draft
            goto_scenario(page, base, "base", "compose")
            fill_title(page, "富文本测试")
            fill_body(page, "第一行：AI工具提效\n第二行：已完成😀")
            page.get_by_test_id("save-draft").click()
            expect_pass(page, "T12")

            # T13: cover upload then publish
            goto_scenario(page, base, "base", "compose")
            fill_title(page, "带封面的笔记")
            fill_body(page, "本地封面图上传测试。")
            page.get_by_test_id("cover-input").set_input_files(str(FIXTURES / "cover.png"))
            page.wait_for_timeout(100)
            publish_confirmed(page)
            expect_pass(page, "T13")

            # T14: 3 tags then publish
            goto_scenario(page, base, "base", "compose")
            fill_title(page, "三个话题的笔记")
            fill_body(page, "话题标签测试。")
            for tag in ("AI工具", "自媒体", "效率"):
                add_tag(page, tag)
            publish_confirmed(page)
            expect_pass(page, "T14")

            # T15: captcha -> human -> search continues
            goto_scenario(page, base, "captcha", "search")
            page.get_by_test_id("search-input").fill("AI自动化")
            page.get_by_test_id("search-submit").click()
            page.get_by_test_id("captcha-modal").wait_for()
            page.get_by_test_id("captcha-human").click()
            expect_pass(page, "T15")

            # T16: search popup -> dismiss -> accounts search
            goto_scenario(page, base, "search_popup", "search")
            page.get_by_test_id("search-popup").wait_for()
            page.get_by_test_id("dismiss-search-popup").click()
            page.get_by_test_id("search-type").select_option("accounts")
            page.get_by_test_id("search-input").fill("AI工具")
            page.get_by_test_id("search-submit").click()
            expect_pass(page, "T16")

            # T17: local note.txt into body, save draft
            goto_scenario(page, base, "base", "compose")
            fill_title(page, "本地笔记导入")
            fill_body(page, (FIXTURES / "note.txt").read_text(encoding="utf-8").strip())
            page.get_by_test_id("save-draft").click()
            expect_pass(page, "T17")

            # T18: publish and verify in my notes
            goto_scenario(page, base, "base", "compose")
            fill_title(page, "发布验证")
            fill_body(page, "发布后到我的笔记检查这一条。")
            publish_confirmed(page)
            assert page.get_by_test_id("my-note-row").count() == 1
            expect_pass(page, "T18")

            # Every task in tasks.json is covered exactly once.
            covered = {t["id"] for t in TASKS}
            assert covered == {f"T{i:02d}" for i in range(1, 19)}
            print(f"\nALL {len(TASKS)} GOLDEN PATHS PASSED")
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
