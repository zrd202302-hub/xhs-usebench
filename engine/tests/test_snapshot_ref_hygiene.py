"""Regression: old hidden nodes must not keep stale data-agent-ref values.

When a visible node is hidden and another visible node takes the same ordinal
ref in the next snapshot, stale attributes would make Locator strict mode find
two elements for one ref.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from engine.driver import DEFAULT_EDGE  # noqa: E402
from engine.snapshot import capture  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=DEFAULT_EDGE, headless=True)
        page = browser.new_page()
        page.set_content("<button id=a>A</button><button id=b>B</button>")
        s1 = capture(page)
        assert len(s1["nodes"]) == 2
        first_ref = s1["nodes"][0]["ref"]

        # Hide A; B survives with a stale ref and now gets the first ordinal.
        page.evaluate("document.getElementById('a').style.display = 'none'")
        s2 = capture(page)
        assert [n["name"] for n in s2["nodes"]] == ["B"]
        ref = s2["nodes"][0]["ref"]
        count = page.locator('[data-agent-ref="' + ref + '"]').count()
        assert count == 1, f"ref {ref} matched {count} elements (stale attribute)"
        assert page.locator('[data-agent-ref="' + first_ref + '"]').count() == 1
        browser.close()
    print("SNAPSHOT REF HYGIENE TEST PASSED")


if __name__ == "__main__":
    main()
