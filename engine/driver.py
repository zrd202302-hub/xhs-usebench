"""Playwright driver for the structured half of the hybrid engine.

The driver exposes a small action space:
  snapshot(), click(ref), fill(ref, text), select(ref, value),
  upload(ref, path), press(key), screenshot(path), state().

Refs (e1, e2, ...) are assigned by the latest snapshot() and are valid for
the current DOM. After a re-render, take a fresh snapshot.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

from playwright.sync_api import sync_playwright

from .snapshot import capture


DEFAULT_EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


class StructuredDriver:
    def __init__(
        self,
        headless: bool = True,
        executable_path: str = DEFAULT_EDGE,
        viewport=(1280, 900),
        record_video_dir: str | Path | None = None,
    ):
        self._pw = None
        self._browser = None
        self.context = None
        self.page = None
        self.headless = headless
        self.executable_path = executable_path
        self.viewport = {"width": viewport[0], "height": viewport[1]}
        self.record_video_dir = str(record_video_dir) if record_video_dir else None
        self._video = None
        self.last_video_path = None
        self.metrics = self._new_metrics()

    @staticmethod
    def _new_metrics():
        return {
            "started_at": time.perf_counter(),
            "actions": 0,
            "action_counts": {},
            "snapshots": 0,
            "gotos": 0,
            "artifact_screenshots": 0,
        }

    def reset_metrics(self):
        self.metrics = self._new_metrics()
        return self

    def metrics_snapshot(self) -> dict:
        out = dict(self.metrics)
        out["action_counts"] = dict(self.metrics.get("action_counts", {}))
        out["elapsed_s"] = round(time.perf_counter() - self.metrics["started_at"], 3)
        out.pop("started_at", None)
        return out

    def _record_action(self, name: str):
        self.metrics["actions"] = self.metrics.get("actions", 0) + 1
        counts = self.metrics.setdefault("action_counts", {})
        counts[name] = counts.get(name, 0) + 1

    def start(self):
        if self.page is not None:
            return self
        self._pw = sync_playwright().start()
        self._browser = self._pw.chromium.launch(
            executable_path=self.executable_path,
            headless=self.headless,
            args=["--no-sandbox"],
        )
        kwargs = {"viewport": self.viewport}
        if self.record_video_dir:
            kwargs["record_video_dir"] = self.record_video_dir
            kwargs["record_video_size"] = self.viewport
        self.context = self._browser.new_context(**kwargs)
        self.page = self.context.new_page()
        self._video = self.page.video
        return self

    def close(self):
        video = self._video
        try:
            if self.context:
                self.context.close()
            if self._browser:
                self._browser.close()
        finally:
            if video is not None:
                try:
                    self.last_video_path = video.path()
                except Exception:
                    self.last_video_path = None
            if self._pw:
                self._pw.stop()
        self._video = None
        self.page = None
        self.context = None
        self._browser = None
        self._pw = None

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc, tb):
        self.close()

    # ---- navigation / observation -------------------------------------

    def goto(self, url: str):
        self.page.goto(url, wait_until="domcontentloaded")
        self.page.wait_for_selector("#app *")
        self.metrics["gotos"] = self.metrics.get("gotos", 0) + 1
        return self

    def snapshot(self, max_text: int = 8000) -> dict:
        self.metrics["snapshots"] = self.metrics.get("snapshots", 0) + 1
        return capture(self.page, max_text=max_text)

    def find(self, snapshot: dict, role: Optional[str] = None, name: Optional[str] = None, name_contains: Optional[str] = None):
        """Small helper used by tests/planners; returns the first matching node."""
        for n in snapshot.get("nodes", []):
            if role and n.get("role") != role:
                continue
            if name is not None and n.get("name") != name:
                continue
            if name_contains is not None and name_contains not in n.get("name", ""):
                continue
            return n
        return None

    # ---- actions -------------------------------------------------------

    def _loc(self, ref: str):
        return self.page.locator('[data-agent-ref="' + ref + '"]')

    def click(self, ref: str, timeout: int = 5000):
        self._loc(ref).click(timeout=timeout)
        self.page.wait_for_timeout(80)
        self._record_action("click")
        return self

    def fill(self, ref: str, text: str, timeout: int = 5000):
        loc = self._loc(ref)
        # Playwright fill() supports input, textarea and contenteditable.
        loc.fill(text, timeout=timeout)
        self.page.wait_for_timeout(40)
        self._record_action("fill")
        return self

    def select(self, ref: str, value: str, timeout: int = 5000):
        self._loc(ref).select_option(value=value, timeout=timeout)
        self.page.wait_for_timeout(80)
        self._record_action("select")
        return self

    def upload(self, ref: str, path: str | Path, timeout: int = 5000):
        self._loc(ref).set_input_files(str(path), timeout=timeout)
        self.page.wait_for_timeout(80)
        self._record_action("upload")
        return self

    def press(self, key: str):
        self.page.keyboard.press(key)
        self.page.wait_for_timeout(40)
        self._record_action("press")
        return self

    def screenshot(self, path: str | Path, full_page: bool = True):
        self.page.screenshot(path=str(path), full_page=full_page)
        self.metrics["artifact_screenshots"] = self.metrics.get("artifact_screenshots", 0) + 1
        return Path(path)

    # ---- app-specific state hook (sandbox only) ------------------------

    def state(self) -> dict:
        return self.page.evaluate("window.__xhs && window.__xhs.getState ? window.__xhs.getState() : null")

    def reset_scenario(self, base_url: str, scenario: str, register: str = "", wait_selector: str = "#app *"):
        suffix = "#/" + register.lstrip("/") if register else ""
        url = base_url.rstrip("/") + "/?scenario=" + scenario + suffix
        self.page.goto(url, wait_until="domcontentloaded")
        self.page.wait_for_selector(wait_selector)
        self.metrics["gotos"] = self.metrics.get("gotos", 0) + 1
        return self
