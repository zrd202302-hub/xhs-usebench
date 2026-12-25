"""Run deterministic skill plans on the held-out tasks (solvability check).

This verifies that the held-out tasks and their evaluators are fair and
solvable before a model is scored on them. It is NOT an AI result.

Run:
    python benchmark/run_heldout_golden.py
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from engine.driver import StructuredDriver  # noqa: E402
from engine.skills import XhsSkills  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from evaluators import evaluate  # noqa: E402
from heldout_plans import PLANS, START  # noqa: E402
from run_skill_plans import start_server  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-prefix", default=str(HERE / "results" / "heldout_golden"))
    args = parser.parse_args()

    payload = json.loads((HERE / "heldout_tasks.json").read_text(encoding="utf-8"))
    tasks = payload["tasks"]
    out_prefix = Path(args.out_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    jsonl_path = out_prefix.with_name(out_prefix.name + "_" + run_id + ".jsonl")
    summary_path = out_prefix.with_name(out_prefix.name + "_" + run_id + "_summary.md")

    server, base = start_server()
    records = []
    try:
        with StructuredDriver(headless=True) as driver:
            vision = SparseVision(out_dir=HERE / "artifacts")
            for task in tasks:
                driver.reset_metrics()
                skills = XhsSkills(driver, vision)
                started = time.perf_counter()
                error = None
                try:
                    driver.goto(base + START[task["id"]])
                    PLANS[task["id"]](skills)
                except Exception as exc:
                    error = f"{type(exc).__name__}: {exc}"
                duration_ms = round((time.perf_counter() - started) * 1000, 1)
                state = driver.state() or {}
                result = evaluate(task["id"], state)
                rec = {
                    "run_id": run_id,
                    "suite": "heldout",
                    "task_id": task["id"],
                    "title": task["title"],
                    "controller": "skill_plan_golden",
                    "passed": bool(result["passed"]),
                    "detail": result["detail"],
                    "evidence": result.get("evidence", {}),
                    "duration_ms": duration_ms,
                    "skill_calls": skills.skill_calls,
                    "vision_reads": skills.vision_reads,
                    "error": error,
                }
                records.append(rec)
                print(("PASS" if rec["passed"] else "FAIL") + "\t" + task["id"] +
                      f"\t{rec['duration_ms']}ms\t" + (error or rec["detail"]))
    finally:
        server.shutdown()

    jsonl_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    passed = sum(1 for r in records if r["passed"])
    lines = [
        f"# XHS-UseBench held-out golden run `{run_id}`",
        "",
        "- controller: deterministic skill plan (solvability check, NOT an AI baseline)",
        f"- passed: {passed}/{len(records)}",
        "",
        "| task | result | duration_ms | skill_calls | error |",
        "|---|---|---:|---:|---|",
    ]
    for r in records:
        lines.append(f"| {r['task_id']} | {'PASS' if r['passed'] else 'FAIL'} | "
                     f"{r['duration_ms']} | {r['skill_calls']} | {r['error'] or ''} |")
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed}/{len(records)} passed")
    print("jsonl:", jsonl_path)
    print("summary:", summary_path)
    if passed != len(records):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
