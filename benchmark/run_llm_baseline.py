"""Run the local Qwen planner over XHS-UseBench tasks and record token usage.

This is a real (but tiny, zero-shot) 1.5B planner baseline, distinct from the
scripted golden controller. It uses only:
  - one compact snapshot per step (no full-page screenshots)
  - read_visual only when it decides to call it
  - a one-JSON-object action space

Example:
    python benchmark/run_llm_baseline.py --tasks T04,T09 --max-steps 12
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
sys.path.insert(0, str(HERE / "tests"))

from engine.driver import StructuredDriver  # noqa: E402
from engine.llm_planner import LocalQwenPlanner, progress_digest  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from evaluators import evaluate  # noqa: E402


def nodes_by_ref(snapshot):
    return {n.get("ref"): n for n in snapshot.get("nodes", [])}


def normalize_select_value(node, value):
    value = str(value or "")
    for o in node.get("options", []):
        if str(o.get("value")) == value or str(o.get("text")) == value:
            return o.get("value")
    for o in node.get("options", []):
        if value and (value in str(o.get("text", "")) or str(o.get("value", "")) in value):
            return o.get("value")
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", default=str(ROOT / ".models" / "Qwen2.5-1.5B-Instruct"))
    parser.add_argument("--tasks", default="T04,T09")
    parser.add_argument("--max-steps", type=int, default=12)
    parser.add_argument("--max-new-tokens", type=int, default=96)
    parser.add_argument("--out-prefix", default=str(HERE / "results" / "llm_baseline"))
    parser.add_argument("--no-vision", action="store_true", help="disable read_visual action (ablation)")
    parser.add_argument("--model-tag", default="Qwen2.5-1.5B-Instruct")
    parser.add_argument("--state-feedback", action="store_true",
                        help="add success criteria + sandbox progress digest to each planner step")
    args = parser.parse_args()

    payload = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
    wanted = {x.strip().upper() for x in args.tasks.split(",") if x.strip()}
    tasks = [t for t in payload["tasks"] if t["id"] in wanted]
    if not tasks:
        raise SystemExit("no matching tasks")

    from smoke_test import start_server

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_prefix = Path(args.out_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_prefix.with_name(out_prefix.name + "_" + run_id + ".jsonl")
    summary_path = out_prefix.with_name(out_prefix.name + "_" + run_id + "_summary.md")

    print("loading planner...", flush=True)
    load_t = time.perf_counter()
    planner = LocalQwenPlanner(args.model_dir, max_new_tokens=args.max_new_tokens, threads=12)
    print("planner loaded in %.1fs" % (time.perf_counter() - load_t), flush=True)

    server, base = start_server()
    records = []
    try:
        with StructuredDriver(headless=True) as d:
            vision = SparseVision(out_dir=HERE / "artifacts")
            for task in tasks:
                d.reset_metrics()
                d.goto(base + "/?scenario=" + task["scenario"])
                # after scenario reset the app routes to dashboard/login automatically
                history = []
                visual_obs = ""
                steps = []
                prompt_tokens_total = 0
                completion_tokens_total = 0
                generation_ms_total = 0.0
                max_prompt_tokens = 0
                started = time.perf_counter()
                error = None
                stop_reason = "max_steps"
                try:
                    for step_i in range(args.max_steps):
                        snap = d.snapshot(max_text=3000)
                        state_now = d.state() or {}
                        res = planner.step(
                            task["instruction"], snap, history=history, visual_obs=visual_obs,
                            success_criteria=str(task.get("success_criteria", "")) if args.state_feedback else "",
                            progress=progress_digest(state_now) if args.state_feedback else "",
                        )
                        prompt_tokens_total += res["prompt_tokens"]
                        completion_tokens_total += res["completion_tokens"]
                        generation_ms_total += res["generation_ms"]
                        max_prompt_tokens = max(max_prompt_tokens, res["prompt_tokens"])
                        action = res["action"]
                        step_record = {
                            "step": step_i + 1,
                            "prompt_tokens": res["prompt_tokens"],
                            "completion_tokens": res["completion_tokens"],
                            "generation_ms": res["generation_ms"],
                            "raw": res["text"][:500],
                            "action": action,
                        }
                        steps.append(step_record)
                        print(task["id"], "step", step_i + 1, "action=", action, "raw=", repr(res["text"][:160]), flush=True)
                        if action is None:
                            error = "unparseable action"
                            stop_reason = "parse_error"
                            break
                        act = str(action.get("action", "")).lower()
                        # accept common synonyms for a tiny zero-shot model
                        act = {
                            "type": "fill", "input": "fill", "enter_text": "fill",
                            "select_option": "select", "finish": "done", "stop": "done",
                        }.get(act, act)
                        if act == "done":
                            stop_reason = "done"
                            break

                        if act == "read_visual":
                            if args.no_vision:
                                error = "vision disabled"
                                stop_reason = "vision_disabled"
                                break
                            v = vision.read_visual_nodes(d.page, snap)
                            visual_obs = "OCR lines: " + " | ".join(v["lines"]) + " ; top_topic=" + str(v["top_topic"]) + " (" + str(v["top_topic_pct"]) + "%)"
                            history.append({"action": "read_visual", "lines": v["lines"], "top_topic": v["top_topic"]})
                            continue

                        try:
                            if act == "press":
                                d.press(str(action.get("key", "Enter")))
                            else:
                                ref = action.get("ref")
                                node = nodes_by_ref(snap).get(ref)
                                if node is None:
                                    raise ValueError("unknown ref " + str(ref))
                                if act == "click" and node.get("visual"):
                                    if args.no_vision:
                                        raise ValueError("vision disabled for visual node")
                                    v = vision.read_visual_nodes(d.page, snap)
                                    visual_obs = "OCR lines: " + " | ".join(v["lines"]) + " ; top_topic=" + str(v["top_topic"]) + " (" + str(v["top_topic_pct"]) + "%)"
                                    history.append({"action": "click_visual", "ref": ref, "top_topic": v["top_topic"]})
                                    print("VISUAL", task["id"], "top_topic=", v["top_topic"], flush=True)
                                    continue
                                if act == "click":
                                    d.click(ref)
                                elif act == "fill" and node.get("role") in ("button", "link"):
                                    # tiny-model tool-schema repair: filling a button/link means click it
                                    d.click(ref)
                                elif act == "fill" and node.get("role") == "combobox":
                                    # tiny-model tool-schema correction: fill on a dropdown means select
                                    val = normalize_select_value(node, action.get("text"))
                                    d.select(ref, str(val))
                                elif act == "fill":
                                    d.fill(ref, str(action.get("text", "")).rstrip("\n"))
                                elif act == "select":
                                    val = normalize_select_value(node, action.get("value"))
                                    d.select(ref, str(val))
                                elif act == "upload":
                                    path = str(action.get("path", ""))
                                    p = Path(path)
                                    if not p.exists():
                                        p = HERE / "fixtures" / Path(path).name
                                    d.upload(ref, p)
                                else:
                                    raise ValueError("unknown action " + str(act))
                            history.append(action)
                        except Exception as exc:
                            bad = dict(action)
                            bad["error"] = type(exc).__name__ + ": " + str(exc)[:180]
                            history.append(bad)
                            print("ACTION_ERROR", task["id"], bad["error"][:200], flush=True)
                            continue

                        # Save a call if the task is already objectively passed.
                        if evaluate(task["id"], d.state() or {}).get("passed"):
                            stop_reason = "passed_before_done"
                            break
                except Exception as exc:
                    error = type(exc).__name__ + ": " + str(exc)
                    stop_reason = "exception"

                duration_ms = round((time.perf_counter() - started) * 1000, 1)
                ev = evaluate(task["id"], d.state() or {})
                rec = {
                    "run_id": run_id,
                    "task_id": task["id"],
                    "title": task["title"],
                    "model": args.model_tag,
                    "max_steps": args.max_steps,
                    "passed": bool(ev["passed"]),
                    "detail": ev["detail"],
                    "stop_reason": stop_reason,
                    "error": error,
                    "steps": len(steps),
                    "prompt_tokens_total": prompt_tokens_total,
                    "completion_tokens_total": completion_tokens_total,
                    "total_tokens": prompt_tokens_total + completion_tokens_total,
                    "max_prompt_tokens": max_prompt_tokens,
                    "generation_ms_total": round(generation_ms_total, 1),
                    "duration_ms": duration_ms,
                    "actions": history,
                    "step_log": steps,
                    "human_events": [e.get("type") for e in (d.state() or {}).get("humanEvents", [])],
                    "llm_rounds": len(steps),
                }
                records.append(rec)
                print("RESULT", task["id"], "PASS" if rec["passed"] else "FAIL", "steps", rec["steps"], "tokens", rec["total_tokens"], "error", rec["error"], flush=True)
    finally:
        server.shutdown()

    jsonl_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")
    passed = sum(1 for r in records if r["passed"])
    lines = [
        f"# Local LLM baseline `{run_id}`",
        "",
        f"- model: {args.model_tag} (CPU, float32, max_new_tokens={args.max_new_tokens}, no fine-tune)",
        f"- max_steps: {args.max_steps}",
        f"- passed: {passed}/{len(records)}",
        f"- total tokens: {sum(r['total_tokens'] for r in records)}",
        f"- total llm rounds: {sum(r['llm_rounds'] for r in records)}",
        f"- max prompt tokens: {max((r['max_prompt_tokens'] for r in records), default=0)}",
        "",
        "| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |",
        "|---|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for r in records:
        lines.append("| %s | %s | %s | %s | %s | %.1f | %.1f | %s | %s |" % (
            r["task_id"], "PASS" if r["passed"] else "FAIL", r["steps"], r["total_tokens"],
            r["max_prompt_tokens"], r["generation_ms_total"] / 1000, r["duration_ms"] / 1000,
            r["stop_reason"], (r["error"] or "").replace("|", "/"),
        ))
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed}/{len(records)} passed")
    print("jsonl:", jsonl_path)
    print("summary:", summary_path)


if __name__ == "__main__":
    main()
