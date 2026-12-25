"""Run the deterministic high-level skill plans and record their footprint.

This is a second scripted ceiling check (not an AI baseline): all 18 tasks are
solved by calling the semantic skill layer in ``engine/skills.py``.

Run:
    python benchmark/run_skill_plans.py
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from engine.driver import StructuredDriver  # noqa: E402
from engine.skills import XhsSkills  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from evaluators import evaluate  # noqa: E402
from skill_plans import PLANS, START  # noqa: E402


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def start_server():
    handler = partial(QuietHandler, directory=str(HERE / "sandbox"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="", help="comma separated ids; default all")
    parser.add_argument("--out-prefix", default=str(HERE / "results" / "skill_plans"))
    args = parser.parse_args()

    payload = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
    tasks = payload["tasks"]
    if args.tasks:
        wanted = {x.strip().upper() for x in args.tasks.split(",") if x.strip()}
        tasks = [t for t in tasks if t["id"] in wanted]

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
                metrics = driver.metrics_snapshot()
                record = {
                    "run_id": run_id,
                    "task_id": task["id"],
                    "title": task["title"],
                    "categories": task["categories"],
                    "scenario": task["scenario"],
                    "controller": "skill_plan",
                    "passed": bool(result["passed"]),
                    "detail": result["detail"],
                    "evidence": result.get("evidence", {}),
                    "duration_ms": duration_ms,
                    "actions": metrics["actions"],
                    "action_counts": metrics["action_counts"],
                    "snapshots": metrics["snapshots"],
                    "gotos": metrics["gotos"],
                    "vision_reads": skills.vision_reads,
                    "vision_elapsed_s": round(skills.vision_elapsed_s, 3),
                    "skill_calls": skills.skill_calls,
                    "skill_trace": skills.trace,
                    "human_events": [e.get("type") for e in state.get("humanEvents", [])],
                    "error": error,
                }
                records.append(record)
                mark = "PASS" if record["passed"] else "FAIL"
                print(
                    f"{mark}\t{task['id']}\t{record['duration_ms']}ms\t"
                    f"actions={record['actions']}\tskills={record['skill_calls']}\t"
                    f"snapshots={record['snapshots']}\t" + (error or "")
                )
    finally:
        server.shutdown()

    jsonl_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    passed = sum(1 for r in records if r["passed"])
    total = len(records)
    lines = [
        f"# XHS-UseBench skill-plan run `{run_id}`",
        "",
        "- controller: `skill_plan` (deterministic high-level skill calls, NOT an AI baseline)",
        f"- passed: {passed}/{total}",
        f"- total duration: {sum(r['duration_ms'] for r in records)/1000:.1f}s",
        f"- total skill calls: {sum(r['skill_calls'] for r in records)}",
        f"- total primitive actions: {sum(r['actions'] for r in records)}",
        f"- total snapshots: {sum(r['snapshots'] for r in records)}",
        f"- vision reads: {sum(r['vision_reads'] for r in records)}",
        "",
        "| task | result | skill_calls | actions | snapshots | vision_reads | error |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for r in records:
        lines.append(
            f"| {r['task_id']} | {'PASS' if r['passed'] else 'FAIL'} | {r['skill_calls']} | "
            f"{r['actions']} | {r['snapshots']} | {r['vision_reads']} | {r['error'] or ''} |"
        )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed}/{total} passed")
    print("jsonl:", jsonl_path)
    print("summary:", summary_path)


if __name__ == "__main__":
    main()
