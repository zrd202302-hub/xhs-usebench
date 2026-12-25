"""MCP server for the AIHT 2027 5.2 hybrid Computer/Browser Use engine.

Run (stdio transport, for an MCP client such as Harness):
    python engine/mcp_server.py

It starts a local copy of XHS-UseBench sandbox on a random loopback port and
exposes compact snapshots + ref-based actions. Playwright is thread-affine, so
all driver calls go through one dedicated worker thread (a 1-worker executor).

Environment:
    AIHT_HEADLESS=0   # show the browser window (default: headless)
"""

from __future__ import annotations

import atexit
import os
import queue
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mcp.server.mcpserver import MCPServer  # noqa: E402

from benchmark.evaluators import evaluate  # noqa: E402
from engine.driver import DEFAULT_EDGE, StructuredDriver  # noqa: E402
from engine.vision import SparseVision  # noqa: E402


ARTIFACTS = ROOT / "benchmark" / "artifacts"
TASKS_FILE = ROOT / "benchmark" / "tasks.json"
SANDBOX_DIR = ROOT / "benchmark" / "sandbox"

_sandbox_server: ThreadingHTTPServer | None = None
_base_url: str | None = None
_driver: StructuredDriver | None = None
_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="aiht-driver")
_lock = threading.Lock()


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def ensure_sandbox() -> str:
    global _sandbox_server, _base_url
    with _lock:
        if _base_url:
            return _base_url
        handler = partial(QuietHandler, directory=str(SANDBOX_DIR))
        _sandbox_server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=_sandbox_server.serve_forever, daemon=True, name="aiht-sandbox")
        thread.start()
        _base_url = f"http://127.0.0.1:{_sandbox_server.server_port}"
        return _base_url


def _call_driver(fn):
    """Run fn(driver) on the single Playwright worker thread and wait."""
    ensure_sandbox()

    def job():
        global _driver
        if _driver is None:
            headless = os.environ.get("AIHT_HEADLESS", "1").lower() not in ("0", "false", "no")
            _driver = StructuredDriver(headless=headless, executable_path=DEFAULT_EDGE).start()
        return fn(_driver)

    future = _executor.submit(job)
    return future.result(timeout=180)


def _close_all():
    try:
        if _driver is not None:
            _call_driver(lambda d: d.close())
    except Exception:
        pass
    try:
        _executor.shutdown(wait=False, cancel_futures=True)
    except Exception:
        pass


atexit.register(_close_all)


server = MCPServer(
    name="aiht2027-5.2-computer-use",
    title="AIHT 2027 5.2 · XHS Computer Use Engine",
    description=(
        "Structured-first Computer/Browser Use engine for the XHS-UseBench sandbox. "
        "Use browser_snapshot to get nodes with ref; pass ref to click/fill/select/upload. "
        "Call browser_read_visual only when snapshot.visual_fallback_suggested is true "
        "(e.g. canvas), then finish with structured actions."
    ),
)


def _with_snapshot(result: dict, snapshot: dict | None = None) -> dict:
    if snapshot is None:
        snapshot = _call_driver(lambda d: d.snapshot())
    return {"ok": True, "result": result, "snapshot": snapshot}


@server.tool()
def browser_start() -> dict:
    """Start/verify the loopback sandbox and the Playwright browser. Returns base_url."""
    base = ensure_sandbox()
    _call_driver(lambda d: True)
    return {"ok": True, "base_url": base, "headless": os.environ.get("AIHT_HEADLESS", "1") != "0"}


@server.tool()
def browser_goto(path: str = "/?scenario=base#/dashboard") -> dict:
    """Navigate to a sandbox path (e.g. /?scenario=base#/search) or full http URL; returns a fresh snapshot."""
    base = ensure_sandbox()
    url = path if path.startswith("http") else base.rstrip("/") + ("/" if not path.startswith("/") else "") + path

    def go(d):
        d.goto(url)
        return d.snapshot()

    snap = _call_driver(go)
    return {"ok": True, "url": url, "snapshot": snap}


@server.tool()
def browser_snapshot(max_text: int = 8000) -> dict:
    """Get the compact DOM/accessibility snapshot: visible nodes with ref/role/name/value/bbox plus clipped page text."""
    return _call_driver(lambda d: d.snapshot(max_text=max_text))


@server.tool()
def browser_click(ref: str) -> dict:
    """Click the node whose ref came from the latest snapshot. Returns a fresh snapshot."""
    _call_driver(lambda d: d.click(ref))
    return _with_snapshot({"action": "click", "ref": ref})


@server.tool()
def browser_fill(ref: str, text: str) -> dict:
    """Fill a textbox/searchbox/contenteditable node (by latest ref). Returns a fresh snapshot."""
    _call_driver(lambda d: d.fill(ref, text))
    return _with_snapshot({"action": "fill", "ref": ref})


@server.tool()
def browser_select(ref: str, value: str) -> dict:
    """Select an option from a combobox node. Returns a fresh snapshot."""
    _call_driver(lambda d: d.select(ref, value))
    return _with_snapshot({"action": "select", "ref": ref, "value": value})


@server.tool()
def browser_upload(ref: str, path: str) -> dict:
    """Upload files to a fileupload node. Returns a fresh snapshot."""
    _call_driver(lambda d: d.upload(ref, path))
    return _with_snapshot({"action": "upload", "ref": ref, "path": path})


@server.tool()
def browser_press(key: str) -> dict:
    """Press a keyboard key (e.g. Enter, Escape). Returns a fresh snapshot."""
    _call_driver(lambda d: d.press(key))
    return _with_snapshot({"action": "press", "key": key})


@server.tool()
def browser_screenshot(name: str = "mcp_screenshot") -> dict:
    """Save a full-page screenshot in benchmark/artifacts and return its path. Prefer browser_read_visual for canvas tasks."""
    safe = "".join(ch if (ch.isalnum() or ch in "-_") else "_" for ch in (name or "shot"))[:60]
    out = ARTIFACTS / (safe + ".png")
    _call_driver(lambda d: d.screenshot(out, full_page=True))
    return {"ok": True, "path": str(out)}


@server.tool()
def browser_read_visual(only_ref: str = "") -> dict:
    """Sparse visual fallback: screenshot only visual/canvas node(s), OCR locally, return lines and top_topic."""
    def go(d):
        snap = d.snapshot()
        vision = SparseVision(out_dir=ARTIFACTS)
        res = vision.read_visual_nodes(d.page, snap, only_ref=only_ref or None)
        return {
            "lines": res["lines"],
            "top_topic": res["top_topic"],
            "top_topic_pct": res["top_topic_pct"],
            "reads": [{k: r[k] for k in ("ref", "image", "elapsed_s", "lines")} for r in res["reads"]],
        }
    return _call_driver(go)


@server.tool()
def browser_state() -> dict:
    """Read the sandbox's full state JSON via window.__xhs.getState() (sandbox-only verification hook)."""
    return _call_driver(lambda d: d.state() or {})


@server.tool()
def browser_evaluate(task_id: str) -> dict:
    """Evaluate the current sandbox state against one benchmark task (T01..T18). Returns passed/detail/evidence."""
    state = _call_driver(lambda d: d.state() or {})
    r = evaluate(task_id, state)
    return dict(r, task_id=task_id)


@server.tool()
def benchmark_list_tasks() -> dict:
    """List the 18 XHS-UseBench tasks with scenario, instruction and success criteria."""
    import json
    return json.loads(TASKS_FILE.read_text(encoding="utf-8"))


@server.tool()
def benchmark_start_task(task_id: str) -> dict:
    """Reset the sandbox to the task's scenario and return its instruction. Then follow instruction via snapshot actions."""
    import json
    payload = json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    task = next((t for t in payload["tasks"] if t["id"] == task_id), None)
    if task is None:
        return {"ok": False, "error": f"unknown task_id {task_id}"}
    base = ensure_sandbox()
    url = base + "/?scenario=" + task["scenario"] + "#/dashboard"
    if task["scenario"] == "logged_out":
        url = base + "/?scenario=logged_out"
    snap = _call_driver(lambda d: (d.goto(url), d.snapshot())[1])
    return {"ok": True, "task": task, "snapshot": snap}


def main():
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
