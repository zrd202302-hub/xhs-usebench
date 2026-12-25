"""Skill-level LLM planner baseline (Qwen2.5-1.5B-Instruct, zero-shot).

This is the experimental contrast to the ref-level baseline in
``run_llm_baseline.py``. The model sees a short skill menu plus state/page
text, and emits a semantic skill call with arguments. The evaluator's success
criteria are deliberately NOT shown to the planner.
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
from engine.llm_planner import LocalQwenPlanner  # noqa: E402
from engine.skill_planner import (  # noqa: E402
    SKILL_SYSTEM_PROMPT, build_skill_user_prompt, parse_skill_action,
    execute_skill, SkillCallError,
)
from engine.skills import XhsSkills  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from evaluators import evaluate  # noqa: E402
from skill_plans import START  # noqa: E402


def qwen_generate(planner, user, max_new_tokens, system_prompt=SKILL_SYSTEM_PROMPT):
    """Run one chat turn with the loaded local model."""
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user},
    ]
    prompt = planner.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = planner.tok(prompt, return_tensors="pt", truncation=False)
    prompt_tokens = int(inputs.input_ids.shape[1])
    started = time.perf_counter()
    with planner.torch.inference_mode():
        out = planner.model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=planner.tok.eos_token_id,
        )
    new_tokens = out[0][inputs.input_ids.shape[1]:]
    text = planner.tok.decode(new_tokens, skip_special_tokens=True).strip()
    return {
        "text": text,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": int(new_tokens.shape[0]),
        "generation_ms": round((time.perf_counter() - started) * 1000, 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", default=str(ROOT / ".models" / "Qwen2.5-1.5B-Instruct"))
    ap.add_argument("--model-tag", default="Qwen2.5-1.5B-Instruct-skill")
    ap.add_argument("--tasks", default="")
    ap.add_argument("--max-steps", type=int, default=12)
    ap.add_argument("--max-new-tokens", type=int, default=160)
    ap.add_argument("--out-prefix", default=str(HERE / "results" / "skill_llm_baseline"))
    args = ap.parse_args()

    payload = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
    tasks = payload["tasks"]
    if args.tasks:
        wanted = {x.strip().upper() for x in args.tasks.split(",") if x.strip()}
        tasks = [t for t in tasks if t["id"] in wanted]

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_prefix = Path(args.out_prefix)
    jsonl_path = out_prefix.with_name(out_prefix.name + "_" + run_id + ".jsonl")
    summary_path = out_prefix.with_name(out_prefix.name + "_" + run_id + "_summary.md")
    out_prefix.parent.mkdir(parents=True, exist_ok=True)

    print("loading planner...", flush=True)
    load_t = time.perf_counter()
    planner = LocalQwenPlanner(args.model_dir, max_new_tokens=args.max_new_tokens, threads=12)
    print("planner loaded in %.1fs" % (time.perf_counter() - load_t), flush=True)

    from smoke_test import start_server

    server, base = start_server()
    records = []
    try:
        with StructuredDriver(headless=True) as d:
            vision = SparseVision(out_dir=HERE / "artifacts")
            for task in tasks:
                d.reset_metrics()
                d.goto(base + START[task["id"]])
                skills = XhsSkills(d, vision)
                history = []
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
                        state = d.state() or {}
                        user = build_skill_user_prompt(task["instruction"], state, snap, history)
                        gen = qwen_generate(planner, user, args.max_new_tokens)
                        prompt_tokens_total += gen["prompt_tokens"]
                        completion_tokens_total += gen["completion_tokens"]
                        generation_ms_total += gen["generation_ms"]
                        max_prompt_tokens = max(max_prompt_tokens, gen["prompt_tokens"])
                        action = parse_skill_action(gen["text"])
                        step = {
                            "step": step_i + 1,
                            "prompt_tokens": gen["prompt_tokens"],
                            "completion_tokens": gen["completion_tokens"],
                            "generation_ms": gen["generation_ms"],
                            "raw": gen["text"][:600],
                            "action": action,
                        }
                        steps.append(step)
                        print(task["id"], "step", step_i + 1, "action=", action,
                              "raw=", repr(gen["text"][:140]), flush=True)
                        if action is None:
                            error = "unparseable skill action"
                            stop_reason = "parse_error"
                            break
                        skill_name = str(action.get("skill", "")).strip().lower()
                        if skill_name in ("done", "finish", "stop"):
                            stop_reason = "done"
                            break
                        try:
                            result = execute_skill(skills, action)
                        except Exception as exc:
                            result = {"ok": False, "skill": skill_name,
                                      "error": type(exc).__name__ + ": " + str(exc)[:300]}
                            history.append(result)
                            step["result"] = result
                            print("SKILL_ERROR", task["id"], result["error"][:240], flush=True)
                            continue
                        history.append(result)
                        step["result"] = result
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
                    "max_new_tokens": args.max_new_tokens,
                    "passed": bool(ev["passed"]),
                    "detail": ev["detail"],
                    "stop_reason": stop_reason,
                    "error": error,
                    "llm_rounds": len(steps),
                    "prompt_tokens_total": prompt_tokens_total,
                    "completion_tokens_total": completion_tokens_total,
                    "total_tokens": prompt_tokens_total + completion_tokens_total,
                    "max_prompt_tokens": max_prompt_tokens,
                    "generation_ms_total": round(generation_ms_total, 1),
                    "duration_ms": duration_ms,
                    "skill_calls": skills.skill_calls,
                    "actions": d.metrics.get("actions", 0),
                    "snapshots": d.metrics.get("snapshots", 0),
                    "vision_reads": skills.vision_reads,
                    "skill_history": history,
                    "steps_detail": steps,
                }
                records.append(rec)
                print("RESULT", task["id"], "PASS" if rec["passed"] else "FAIL",
                      "steps", rec["llm_rounds"], "tokens", rec["total_tokens"],
                      "error", rec["error"], flush=True)
    finally:
        server.shutdown()

    jsonl_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    passed = sum(1 for r in records if r["passed"])
    lines = [
        f"# Skill-level LLM baseline `{run_id}`",
        "",
        f"- model: {args.model_tag} (CPU, float32, no fine-tune; max_new_tokens={args.max_new_tokens})",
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
        lines.append(
            f"| {r['task_id']} | {'PASS' if r['passed'] else 'FAIL'} | {r['llm_rounds']} | "
            f"{r['total_tokens']} | {r['max_prompt_tokens']} | "
            f"{r['generation_ms_total']/1000:.1f} | {r['duration_ms']/1000:.1f} | "
            f"{r['stop_reason']} | {r['error'] or ''} |"
        )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed}/{len(records)} passed")
    print("jsonl:", jsonl_path)
    print("summary:", summary_path)


if __name__ == "__main__":
    main()
