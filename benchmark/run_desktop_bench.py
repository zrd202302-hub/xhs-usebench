"""Run the native Windows UIA desktop smoke tasks with pywinauto.

This is a scripted oracle/smoke, not an LLM result. It demonstrates that the
benchmark also covers a real native desktop window (WinForms), not only the
browser sandbox. It is deliberately listed separately from the 18 Web tasks.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from desktop_evaluators import evaluate_desktop  # noqa: E402
from scripts.build_desktop_app import build  # noqa: E402


WINDOW_TITLE = "XHS 桌面便签 | AIHT 2027"


def _fill_and_save(win, task):
    expected = task["expected"]
    actions = 0
    win.child_window(auto_id="txtTitle", control_type="Edit").set_edit_text(expected["title"])
    actions += 1
    win.child_window(auto_id="txtBody", control_type="Edit").set_edit_text(expected["body"])
    actions += 1
    if expected["autoSave"]:
        checkbox = win.child_window(auto_id="chkAutoSave", control_type="CheckBox")
        checkbox.toggle()
        actions += 1
        if checkbox.get_toggle_state() != 1:
            raise RuntimeError("checkbox did not become checked")
    win.child_window(auto_id="btnSave", control_type="Button").invoke()
    actions += 1
    return actions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-prefix", default=str(HERE / "results" / "desktop_smoke"))
    ap.add_argument("--rebuild", action="store_true")
    args = ap.parse_args()

    from pywinauto import Application

    exe = build(force=args.rebuild)
    tasks = json.loads((HERE / "desktop_tasks.json").read_text(encoding="utf-8"))["tasks"]
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_prefix = Path(args.out_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_prefix.with_name(out_prefix.name + "_" + run_id + ".jsonl")
    summary_path = out_prefix.with_name(out_prefix.name + "_" + run_id + "_summary.md")

    records = []
    with tempfile.TemporaryDirectory(prefix="xhs_desktop_") as tmpdir:
        for task in tasks:
            state_path = Path(tmpdir) / (task["id"] + ".json")
            if state_path.exists():
                state_path.unlink()
            started = time.perf_counter()
            error = None
            actions = 0
            app = None
            try:
                app = Application(backend="uia").start(
                    f'"{exe}" "{state_path}"', timeout=20
                )
                win = app.window(title=WINDOW_TITLE)
                win.wait("visible", timeout=20)
                actions = _fill_and_save(win, task)
                # save runs synchronously in the click handler; wait for the file
                # so we don't depend on a UI text label alone.
                deadline = time.time() + 3
                while not state_path.exists() and time.time() < deadline:
                    time.sleep(0.05)
                state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else None
            except Exception as exc:
                state = None
                error = type(exc).__name__ + ": " + str(exc)[:300]
            finally:
                if app is not None:
                    try:
                        app.kill()
                    except Exception:
                        pass
            duration_ms = round((time.perf_counter() - started) * 1000, 1)
            result = evaluate_desktop(task["id"], state)
            rec = {
                "run_id": run_id,
                "task_id": task["id"],
                "title": task["title"],
                "categories": task["categories"],
                "controller": "desktop_scripted_smoke",
                "passed": bool(result["passed"]),
                "detail": result["detail"],
                "duration_ms": duration_ms,
                "uia_actions": actions,
                "error": error,
            }
            records.append(rec)
            print(("PASS" if rec["passed"] else "FAIL") + "\t" + task["id"] + "\t" +
                  rec["detail"] + (("\t" + error) if error else ""))

    jsonl_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    passed = sum(1 for r in records if r["passed"])
    lines = [
        f"# XHS-Desktop-Smoke run `{run_id}`",
        "",
        "- controller: desktop_scripted_smoke (pywinauto UIA, NOT an LLM baseline)",
        "- separate from the 18-task Web benchmark",
        f"- passed: {passed}/{len(records)}",
        f"- total duration: {sum(r['duration_ms'] for r in records)/1000:.1f}s",
        f"- total UIA actions: {sum(r['uia_actions'] for r in records)}",
        "",
        "| task | result | duration_ms | UIA actions | detail | error |",
        "|---|---|---:|---:|---|---|",
    ]
    for r in records:
        lines.append(
            f"| {r['task_id']} | {'PASS' if r['passed'] else 'FAIL'} | {r['duration_ms']} | "
            f"{r['uia_actions']} | {r['detail'].replace('|', '/')} | {r['error'] or ''} |"
        )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{passed}/{len(records)} passed")
    print("jsonl:", jsonl_path)
    print("summary:", summary_path)
    if passed != len(records):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
