"""Run tasks with a supplied controller and log metrics.

Built-in controller `golden` is a scripted oracle/ceiling test (not an AI
model). Its job is to validate the engine and the metric pipeline.
`golden_no_vision` is the ablation: same controller without the canvas OCR.

Usage:
    python benchmark/run_benchmark.py --controller golden
    python benchmark/run_benchmark.py --controller golden --tasks T08,T09
"""

from __future__ import annotations

import argparse
import csv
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
from engine.golden_controller import CONTROLLERS, CONTROLLERS_NO_VISION  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from evaluators import evaluate  # noqa: E402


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
    parser.add_argument("--controller", default="golden", choices=["golden", "golden_no_vision"])
    parser.add_argument("--tasks", default="", help="comma separated ids; default all")
    parser.add_argument("--out-prefix", default=str(HERE / "results" / "golden_engine"))
    parser.add_argument("--headless", action="store_true", default=True)
    args = parser.parse_args()

    payload = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
    tasks = payload["tasks"]
    if args.tasks:
        wanted = [t.strip().upper() for t in args.tasks.split(",") if t.strip()]
        tasks = [t for t in tasks if t["id"] in wanted]

    out_prefix = Path(args.out_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    jsonl_path = out_prefix.with_name(out_prefix.name + "_" + run_id + ".jsonl")
    summary_path = out_prefix.with_name(out_prefix.name + "_" + run_id + "_summary.md")

    server, base = start_server()
    controllers = CONTROLLERS if args.controller == "golden" else CONTROLLERS_NO_VISION
    records = []
    try:
        with StructuredDriver(headless=args.headless) as driver:
            vision = SparseVision(out_dir=HERE / "artifacts")
            from engine.golden_controller import ControllerContext
            for task in tasks:
                driver.reset_metrics()
                ctx = ControllerContext(driver=driver, base_url=base, vision=vision)
                started = time.perf_counter()
                error = None
                try:
                    controllers[task["id"]](ctx)
                except Exception as exc:  # record and continue with next task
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
                    "controller": args.controller,
                    "passed": bool(result["passed"]),
                    "detail": result["detail"],
                    "evidence": result.get("evidence", {}),
                    "duration_ms": duration_ms,
                    "actions": metrics["actions"],
                    "action_counts": metrics["action_counts"],
                    "snapshots": metrics["snapshots"],
                    "gotos": metrics["gotos"],
                    "vision_reads": ctx.vision_reads,
                    "vision_elapsed_s": round(ctx.vision_elapsed_s, 3),
                    "human_events": [e.get("type") for e in state.get("humanEvents", [])],
                    "error": error,
                }
                records.append(record)
                mark = "PASS" if record["passed"] else "FAIL"
                print(f"{mark}\t{task['id']}\t{task['title']}\t{record['duration_ms']}ms\tactions={record['actions']}\tsnapshots={record['snapshots']}\t" + (error or ""))
            driver.metrics.clear()
    finally:
        server.shutdown()

    jsonl_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")
    passed = sum(1 for r in records if r["passed"])
    total = len(records)
    lines = [
        f"# XHS-UseBench run `{run_id}`",
        "",
        f"- controller: `{args.controller}` (scripted oracle, NOT an AI baseline)",
        f"- passed: {passed}/{total}",
        f"- total duration: {sum(r['duration_ms'] for r in records)/1000:.1f}s",
        f"- total actions: {sum(r['actions'] for r in records)}",
        f"- total snapshots: {sum(r['snapshots'] for r in records)}",
        f"- vision reads: {sum(r['vision_reads'] for r in records)}",
        "",
        "| task | result | duration_ms | actions | snapshots | vision_reads | error |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for r in records:
        lines.append(f"| {r['task_id']} | {'PASS' if r['passed'] else 'FAIL'} | {r['duration_ms']} | {r['actions']} | {r['snapshots']} | {r['vision_reads']} | {r['error'] or ''} |")
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed}/{total} passed")
    print("jsonl:", jsonl_path)
    print("summary:", summary_path)


if __name__ == "__main__":
    main()
