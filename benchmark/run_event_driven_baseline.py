"""Plan-once + skill execution + exception replanning (event-driven prototype).

This is the first small test of the proposed flow:
  Planner (LLM, one call) -> Executor (skills, no LLM) -> observe
  -> continue plan; only errors / plan exhaustion / completion trigger another call.

It is not the full Watcher architecture yet (no popup/new-tab mutation watcher).
It DOES avoid calling the LLM after every successful skill.
"""

from __future__ import annotations

import argparse
import copy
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
from engine.llm_planner import LocalQwenPlanner  # noqa: E402
from engine.skill_planner import (  # noqa: E402
    PLAN_SYSTEM_PROMPT, build_plan_user_prompt, parse_skill_plan, execute_skill,
)
from engine.skills import XhsSkills  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from evaluators import evaluate  # noqa: E402
from skill_plans import START  # noqa: E402


def substitute_vars(value, ctx):
    """Replace {{top_topic}} placeholders in a planned skill's arguments."""
    if isinstance(value, str):
        out = value
        for k, v in ctx.items():
            for pat in ("{{" + k + "}}", "{" + k + "}", "<" + k + ">", "$" + k):
                out = out.replace(pat, str(v))
        if out.strip() in ctx:
            return ctx[out.strip()]
        return out
    if isinstance(value, list):
        return [substitute_vars(v, ctx) for v in value]
    if isinstance(value, dict):
        return {k: substitute_vars(v, ctx) for k, v in value.items()}
    return value


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", default=str(ROOT / ".models" / "Qwen2.5-1.5B-Instruct"))
    ap.add_argument("--model-tag", default="Qwen2.5-1.5B-Instruct-event")
    ap.add_argument("--tasks", default="")
    ap.add_argument("--tasks-file", default=str(HERE / "tasks.json"),
                    help="JSON task file; use heldout_tasks.json for held-out checks")
    ap.add_argument("--max-rounds", type=int, default=3,
                    help="max LLM planner calls per task (initial plan + exception replans)")
    ap.add_argument("--max-plan-steps", type=int, default=8)
    ap.add_argument("--max-new-tokens", type=int, default=320)
    ap.add_argument("--out-prefix", default=str(HERE / "results" / "event_driven_baseline"))
    args = ap.parse_args()

    payload = json.loads(Path(args.tasks_file).read_text(encoding="utf-8"))
    tasks = payload["tasks"]
    if args.tasks:
        wanted = {x.strip().upper() for x in args.tasks.split(",") if x.strip()}
        tasks = [t for t in tasks if t["id"] in wanted]

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_prefix = Path(args.out_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_prefix.with_name(out_prefix.name + "_" + run_id + ".jsonl")
    summary_path = out_prefix.with_name(out_prefix.name + "_" + run_id + "_summary.md")

    print("loading planner...", flush=True)
    load_t = time.perf_counter()
    planner = LocalQwenPlanner(args.model_dir, max_new_tokens=args.max_new_tokens, threads=12)
    print("planner loaded in %.1fs" % (time.perf_counter() - load_t), flush=True)

    from run_skill_llm_baseline import qwen_generate
    from smoke_test import start_server

    server, base = start_server()
    records = []
    try:
        with StructuredDriver(headless=True) as d:
            vision = SparseVision(out_dir=HERE / "artifacts")
            for task in tasks:
                d.reset_metrics()
                start = task.get("start") or START[task["id"]]
                d.goto(base + start)
                skills = XhsSkills(d, vision)
                history = []
                plan_rounds = []
                executed = []
                ctx = {}
                prompt_tokens_total = 0
                completion_tokens_total = 0
                generation_ms_total = 0.0
                max_prompt_tokens = 0
                planned_steps_total = 0
                events = []
                stop_reason = "max_plan_rounds"
                error = None
                started = time.perf_counter()
                try:
                    for round_i in range(args.max_rounds):
                        snap = d.snapshot(max_text=3000)
                        state = d.state() or {}
                        user = build_plan_user_prompt(task["instruction"], state, snap, history)
                        if ctx.get("top_topic"):
                            user += (
                                "\n\n新观察：read_visual_topic 返回 top_topic=\""
                                + str(ctx["top_topic"])
                                + "\"。后续 compose 的 tags 可以直接写 \"{{top_topic}}\"（会被替换成该话题）。"
                            )
                        gen = qwen_generate(planner, user, args.max_new_tokens, PLAN_SYSTEM_PROMPT)
                        prompt_tokens_total += gen["prompt_tokens"]
                        completion_tokens_total += gen["completion_tokens"]
                        generation_ms_total += gen["generation_ms"]
                        max_prompt_tokens = max(max_prompt_tokens, gen["prompt_tokens"])
                        plan = parse_skill_plan(gen["text"])
                        pr = {
                            "round": round_i + 1,
                            "prompt_tokens": gen["prompt_tokens"],
                            "completion_tokens": gen["completion_tokens"],
                            "generation_ms": gen["generation_ms"],
                            "raw": gen["text"][:1800],
                            "plan": plan,
                        }
                        plan_rounds.append(pr)
                        if round_i > 0:
                            events.append("replan_after_" + str(events[-1] if events else "unknown"))
                        print(task["id"], "plan round", round_i + 1, "parsed", bool(plan),
                              "steps", len(plan) if plan else 0,
                              "raw=", repr(gen["text"][:220]), flush=True)
                        if plan is None:
                            error = "unparseable plan"
                            stop_reason = "parse_error"
                            break
                        if not plan:
                            events.append("empty_plan")
                            stop_reason = "empty_plan"
                            break
                        if len(plan) > args.max_plan_steps:
                            plan = plan[:args.max_plan_steps]
                        planned_steps_total += len(plan)
                        round_failed = None
                        round_finished = False
                        round_new_info = False
                        round_premature_done = False
                        for j, raw_action in enumerate(plan):
                            action = substitute_vars(copy.deepcopy(raw_action), ctx)
                            name = str(action.get("skill", "")).strip().lower()
                            if name in ("done", "finish", "stop"):
                                if evaluate(task["id"], d.state() or {}).get("passed"):
                                    stop_reason = "passed"
                                else:
                                    stop_reason = "premature_done"
                                    round_premature_done = True
                                    events.append("premature_done")
                                    history.append({
                                        "round": round_i + 1,
                                        "event": "premature_done",
                                        "message": "你刚才标记了 done，但任务还没有通过。"
                                                   "请检查任务要求，补上遗漏步骤后重新规划。",
                                    })
                                    print(task["id"], "PREMATURE DONE -> replan", flush=True)
                                round_finished = True
                                break
                            try:
                                result = execute_skill(skills, action)
                            except Exception as exc:
                                result = {"ok": False, "skill": name,
                                          "error": type(exc).__name__ + ": " + str(exc)[:300]}
                                history.append({"round": round_i + 1, "plan_step": j + 1, **result})
                                pr.setdefault("executed", []).append({"step": j + 1, "action": action, "result": result})
                                round_failed = result["error"]
                                events.append("skill_error")
                                print("SKILL_ERROR", task["id"], name, result["error"][:240], flush=True)
                                break
                            executed.append(name)
                            history.append({"round": round_i + 1, "plan_step": j + 1, **result})
                            pr.setdefault("executed", []).append({"step": j + 1, "action": action, "result": result})
                            had_topic = "top_topic" in ctx
                            if result.get("top_topic"):
                                ctx["top_topic"] = result["top_topic"]
                            print(task["id"], "  exec", j + 1, name, "ok=", result.get("ok"), flush=True)
                            if name == "read_visual_topic" and not had_topic and ctx.get("top_topic") and round_i + 1 < args.max_rounds:
                                # New information is itself an event: stop following the
                                # now-stale plan and let the planner see the OCR value.
                                round_new_info = True
                                events.append("new_observation_top_topic")
                                print(task["id"], "  NEW INFO top_topic=", ctx["top_topic"], "-> replan", flush=True)
                                break
                            if evaluate(task["id"], d.state() or {}).get("passed"):
                                stop_reason = "passed"
                                round_finished = True
                                break
                        if stop_reason == "passed":
                            break
                        if round_failed:
                            continue
                        if round_new_info:
                            continue
                        if round_premature_done:
                            continue
                        if not round_finished:
                            events.append("plan_exhausted")
                            stop_reason = "plan_exhausted"
                    # after loop ended because passed/done/error...
                    if stop_reason in ("passed",):
                        error = error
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
                    "passed": bool(ev["passed"]),
                    "detail": ev["detail"],
                    "stop_reason": stop_reason,
                    "error": error,
                    "llm_rounds": len(plan_rounds),
                    "planned_steps_total": planned_steps_total,
                    "executed_skills": executed,
                    "wakes": max(0, len(plan_rounds) - 1),
                    "events": events,
                    "prompt_tokens_total": prompt_tokens_total,
                    "completion_tokens_total": completion_tokens_total,
                    "total_tokens": prompt_tokens_total + completion_tokens_total,
                    "max_prompt_tokens": max_prompt_tokens,
                    "generation_ms_total": round(generation_ms_total, 1),
                    "duration_ms": duration_ms,
                    "skill_calls": skills.skill_calls,
                    "actions": d.metrics.get("actions", 0),
                    "vision_reads": skills.vision_reads,
                    "plan_rounds": plan_rounds,
                    "skill_history": history,
                }
                records.append(rec)
                print("RESULT", task["id"], "PASS" if rec["passed"] else "FAIL",
                      "llm_calls", rec["llm_rounds"], "wakes", rec["wakes"],
                      "tokens", rec["total_tokens"], "error", rec["error"], flush=True)
    finally:
        server.shutdown()

    jsonl_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    passed = sum(1 for r in records if r["passed"])
    lines = [
        f"# Event-driven (plan-once + exception replan) baseline `{run_id}`",
        "",
        f"- model: {args.model_tag} (CPU, float32, no fine-tune; max_new_tokens={args.max_new_tokens})",
        f"- max planner calls per task: {args.max_rounds}",
        f"- passed: {passed}/{len(records)}",
        f"- total LLM calls: {sum(r['llm_rounds'] for r in records)}",
        f"- total tokens: {sum(r['total_tokens'] for r in records)}",
        f"- max prompt tokens: {max((r['max_prompt_tokens'] for r in records), default=0)}",
        "",
        "| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for r in records:
        lines.append(
            f"| {r['task_id']} | {'PASS' if r['passed'] else 'FAIL'} | {r['llm_rounds']} | "
            f"{r['wakes']} | {r['total_tokens']} | {r['max_prompt_tokens']} | "
            f"{r['generation_ms_total']/1000:.1f} | {r['duration_ms']/1000:.1f} | "
            f"{r['stop_reason']} | {r['error'] or ''} |"
        )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed}/{len(records)} passed")
    print("jsonl:", jsonl_path)
    print("summary:", summary_path)


if __name__ == "__main__":
    main()
