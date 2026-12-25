"""All 18 tasks through the high-level XhsSkills API (deterministic plan).

This locks in that skill contracts (search, compose, save_draft, publish,
human_takeover, read_visual_topic...) remain sufficient and stable.
It is NOT an LLM baseline.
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
from engine.skills import XhsSkills  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from evaluators import evaluate  # noqa: E402
from skill_plans import PLANS, START  # noqa: E402
from smoke_test import start_server  # noqa: E402


def main():
    tasks = __import__("json").loads((ROOT / "benchmark" / "tasks.json").read_text(encoding="utf-8"))["tasks"]
    server, base = start_server()
    passed = 0
    try:
        with StructuredDriver(headless=True) as d:
            vision = SparseVision(out_dir=ROOT / "benchmark" / "artifacts")
            for task in tasks:
                tid = task["id"]
                d.reset_metrics()
                d.goto(base + START[tid])
                skills = XhsSkills(d, vision)
                started = time.perf_counter()
                error = None
                try:
                    PLANS[tid](skills)
                except Exception as exc:  # report and continue to see all failures
                    error = f"{type(exc).__name__}: {exc}"
                result = evaluate(tid, d.state() or {})
                ok = bool(result["passed"]) and error is None
                passed += int(ok)
                print(
                    ("PASS" if ok else "FAIL"),
                    tid,
                    f"{time.perf_counter() - started:.1f}s",
                    f"skills={skills.skill_calls}",
                    ("error=" + error) if error else "",
                )
                if not ok:
                    print(" detail:", result.get("detail"))
    finally:
        server.shutdown()
    print(f"\n{passed}/{len(tasks)} skill-layer paths passed")
    assert passed == len(tasks)
    print("HIGH-LEVEL SKILL LAYER TEST PASSED")


if __name__ == "__main__":
    main()
