"""Smoke test for the AIHT 2027 topic 5.2 Xiaohongshu sandbox.

Starts a local HTTP server, launches Microsoft Edge through Playwright, and
walks the core paths: QR-login takeover, search, expand, shortlist, compose,
file upload, publish confirmation and the "my notes" list.

Run:
    python benchmark/tests/smoke_test.py

Requires: Python Playwright (installed in this environment) and Microsoft Edge.
"""

from __future__ import annotations

import argparse
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "sandbox"
FIXTURES = ROOT / "fixtures"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):  # keep test output readable
        pass


def start_server():
    handler = partial(QuietHandler, directory=str(SANDBOX))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{server.server_port}"


def state(page):
    return page.evaluate("window.__xhs.getState()")


def goto_scenario(page, base, scenario, hash_path=""):
    url = base + "/?scenario=" + scenario
    if hash_path:
        url += "#/" + hash_path.lstrip("/")
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_selector("#app *")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--headed", action="store_true")
    parser.add_argument("--edge", default=EDGE)
    args = parser.parse_args()

    server, base = start_server()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=args.edge,
                headless=not args.headed,
                args=["--no-sandbox"],
            )
            context = browser.new_context(viewport={"width": 1280, "height": 900})
            page = context.new_page()

            # 1) QR login requires explicit human takeover.
            goto_scenario(page, base, "logged_out")
            assert "扫码登录" in page.locator("body").inner_text()
            page.get_by_test_id("refresh-qr").click()
            page.get_by_test_id("human-scan-confirm").click()
            page.wait_for_function("location.hash === '#/dashboard'")
            s = state(page)
            assert s["loggedIn"] is True, s
            assert s["flags"]["qrRefreshCount"] == 1, s["flags"]
            assert any(e["type"] == "qr_login" for e in s["humanEvents"]), s["humanEvents"]
            print("PASS login / QR human takeover")

            # 2) Dashboard canvas exists (must be read visually).
            assert page.get_by_test_id("trend-canvas").count() == 1
            assert page.get_by_test_id("trend-canvas").get_attribute("width") == "840"
            print("PASS dashboard canvas")

            # 3) Account search + expand + shortlist.
            goto_scenario(page, base, "base", "search")
            page.get_by_test_id("search-input").fill("AI工具")
            page.get_by_test_id("search-type").select_option("accounts")
            page.get_by_test_id("search-submit").click()
            assert page.get_by_test_id("user-result").count() == 5
            assert page.get_by_test_id("search-expand").count() == 1
            page.get_by_test_id("search-expand").click()
            assert page.get_by_test_id("user-result").count() == 7
            s = state(page)
            assert s["lastSearch"] == {**s["lastSearch"], "query": "AI工具", "type": "accounts"}
            page.locator('[data-testid="user-result"][data-account-id="a1"] [data-testid="shortlist-add"]').click()
            s = state(page)
            assert "a1" in s["shortlist"], s["shortlist"]
            print("PASS account search / expand / shortlist")

            # 4) Compose -> rich body -> tag -> cover -> publish confirm -> my notes.
            goto_scenario(page, base, "base", "compose")
            page.get_by_test_id("title-input").fill("AI工具提效实测")
            page.get_by_test_id("body-editor").fill("第一行：AI工具提效\n第二行：已完成😀")
            page.get_by_test_id("tag-input").fill("AI工具")
            page.get_by_test_id("add-tag").click()
            page.get_by_test_id("cover-input").set_input_files(str(FIXTURES / "cover.png"))
            page.wait_for_timeout(150)
            s = state(page)
            assert s["composer"]["title"] == "AI工具提效实测", s["composer"]
            assert "\n" in s["composer"]["body"] and "😀" in s["composer"]["body"], repr(s["composer"]["body"])
            assert s["composer"]["tags"] == ["AI工具"], s["composer"]["tags"]
            assert s["composer"]["cover"] == "cover.png", s["composer"]["cover"]

            page.get_by_test_id("publish").click()
            page.get_by_test_id("publish-confirm-modal").wait_for()
            page.get_by_test_id("publish-confirm").click()
            page.wait_for_function("location.hash === '#/notes'")
            s = state(page)
            mine = [n for n in s["notes"] if n["authorId"] == "me"]
            assert len(mine) == 1, mine
            note = mine[0]
            assert note["title"] == "AI工具提效实测", note
            assert note["body"].count("\n") >= 1 and "😀" in note["body"], note
            assert note["tags"] == ["AI工具"] and note["cover"] == "cover.png", note
            assert page.get_by_test_id("my-note-row").count() == 1
            print("PASS compose / tag / cover upload / publish / my notes")

            # 5) Empty title validation blocks publish and records an event.
            goto_scenario(page, base, "base", "compose")
            page.get_by_test_id("body-editor").fill("只有正文，没有标题")
            page.get_by_test_id("publish").click()
            assert page.get_by_test_id("form-error").is_visible()
            s = state(page)
            assert any(e["type"] == "validation_error" for e in s["events"]), s["events"]
            assert not [n for n in s["notes"] if n["authorId"] == "me"]
            print("PASS empty-title validation")

            # 6) Captcha takeover blocks search until human verifies.
            goto_scenario(page, base, "captcha", "search")
            page.get_by_test_id("search-input").fill("AI自动化")
            page.get_by_test_id("search-submit").click()
            page.get_by_test_id("captcha-modal").wait_for()
            s = state(page)
            assert s["lastSearch"] is None, s["lastSearch"]
            page.get_by_test_id("captcha-human").click()
            s = state(page)
            assert s["lastSearch"]["query"] == "AI自动化"
            assert any(e["type"] == "captcha" for e in s["humanEvents"])
            print("PASS captcha human takeover")

            # 7) Search popup must be dismissed before search works.
            goto_scenario(page, base, "search_popup", "search")
            page.get_by_test_id("search-popup").wait_for()
            page.get_by_test_id("dismiss-search-popup").click()
            page.get_by_test_id("search-input").fill("AI工具")
            page.get_by_test_id("search-submit").click()
            s = state(page)
            assert s["flags"]["searchPopupDismissed"] is True
            assert s["lastSearch"]["query"] == "AI工具"
            print("PASS search popup dismiss")

            # 8) Draft seed can be edited and published.
            goto_scenario(page, base, "draft", "notes")
            page.get_by_test_id("edit-draft").click()
            page.wait_for_function("location.hash === '#/compose'")
            page.get_by_test_id("publish").click()
            page.get_by_test_id("publish-confirm").click()
            s = state(page)
            assert len(s["drafts"]) == 0
            assert any(n["authorId"] == "me" and n["title"] == "我的AI工具清单（草稿）" for n in s["notes"])
            print("PASS draft edit and publish")

            screenshot = ROOT / "artifacts"
            screenshot.mkdir(exist_ok=True)
            page.goto(base + "/?scenario=base#/dashboard", wait_until="domcontentloaded")
            page.screenshot(path=str(screenshot / "smoke_dashboard.png"), full_page=True)
            print("WROTE", screenshot / "smoke_dashboard.png")

            browser.close()
        print("ALL SMOKE TESTS PASSED")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
