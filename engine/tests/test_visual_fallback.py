"""T08: structured snapshot detects a canvas, sparse OCR reads it, engine acts.

This is the first end-to-end "hybrid" task: structured DOM for actions,
one canvas-region screenshot only for the visual answer, then structured
actions to compose/publish and deterministic evaluation.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmark"))
sys.path.insert(0, str(ROOT / "benchmark" / "tests"))

from engine.driver import StructuredDriver  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from evaluators import evaluate  # noqa: E402
from smoke_test import start_server  # noqa: E402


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


def one(snap, **kwargs):
    found = nodes(snap, **kwargs)
    if len(found) != 1:
        raise AssertionError(f"expected one node {kwargs}, got {len(found)}")
    return found[0]


def main():
    server, base = start_server()
    try:
        with StructuredDriver(headless=True) as d:
            d.goto(base + "/?scenario=base#/dashboard")
            snap = d.snapshot()
            assert snap["visual_fallback_suggested"] is True
            assert snap["has_canvas"] is True

            vision = SparseVision(out_dir=ROOT / "benchmark" / "artifacts")
            start = time.perf_counter()
            result = vision.read_visual_nodes(d.page, snap)
            total = time.perf_counter() - start
            print("OCR lines:")
            for line in result["lines"]:
                print("  ", line)
            print("top topic:", result["top_topic"], result["top_topic_pct"], "elapsed", round(total, 2), "s")
            for r in result["reads"]:
                print("  image:", r["image"], "ocr_elapsed:", r["elapsed_s"])

            assert result["top_topic"] == "AI自动化", result
            assert result["top_topic_pct"] == 42.0
            assert len(result["reads"]) == 1, "only the visual node should be screenshotted"

            # Continue with structured actions for the rest of T08.
            d.page.goto(base + "/?scenario=base#/compose")
            d.page.wait_for_selector("#app *")
            snap = d.snapshot()
            d.fill(one(snap, role="textbox", name="标题")["ref"], "本周热词观察")
            snap = d.snapshot()
            d.fill(one(snap, role="textbox", name="正文")["ref"], "从图表里找到增长最快的话题，用来做今天的选题。")
            snap = d.snapshot()
            d.click(one(snap, role="button", name="+" + result["top_topic"])["ref"])
            snap = d.snapshot()
            # Confirm we actually selected the topic; snapshot text should include #AI自动化.
            assert "AI自动化" in snap["text"]
            d.click(one(snap, role="button", name="发布")["ref"])
            snap = d.snapshot()
            d.click(one(snap, role="button", name="确认发布")["ref"])
            d.page.wait_for_function("location.hash === '#/notes'")
            ev = evaluate("T08", d.state())
            if not ev["passed"]:
                raise AssertionError(ev)
            print("PASS T08 -", ev["detail"])
            print("visual fallback screenshots:", len(result["reads"]), "OCR total:", round(total, 2), "s")
            print("HYBRID VISUAL FALLBACK TEST PASSED")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
