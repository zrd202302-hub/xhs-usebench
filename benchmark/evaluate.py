"""CLI: check a state snapshot against one task or all tasks.

Usage:
    python benchmark/evaluate.py T01 state.json
    python benchmark/evaluate.py --all state.json
    echo STATE_JSON | python benchmark/evaluate.py T05 -
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from evaluators import evaluate  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task_id", nargs="?")
    parser.add_argument("state_file")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    if args.all and args.task_id:
        parser.error("use either a task id or --all, not both")
    if not args.all and not args.task_id:
        parser.error("provide a task id like T01 or use --all")

    if args.state_file == "-":
        state = json.load(sys.stdin)
    else:
        state = json.loads(Path(args.state_file).read_text(encoding="utf-8"))

    if args.all:
        tasks = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))["tasks"]
        results = []
        for t in tasks:
            r = evaluate(t["id"], state)
            r["task_id"] = t["id"]
            r["title"] = t["title"]
            results.append(r)
        for r in results:
            mark = "PASS" if r["passed"] else "FAIL"
            print(f"{mark}\t{r['task_id']}\t{r['title']}\t{r['detail']}")
        passed = sum(1 for r in results if r["passed"])
        print(f"\n{passed}/{len(results)} passed")
        sys.exit(0 if passed == len(results) else 1)
    else:
        r = evaluate(args.task_id, state)
        print(json.dumps(r, ensure_ascii=False, indent=2))
        sys.exit(0 if r["passed"] else 1)


if __name__ == "__main__":
    main()
