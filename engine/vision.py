"""Sparse visual fallback for the hybrid Computer Use engine.

Only called for visual-only nodes (canvas) or after structured lookup failed.
It screenshots the specific node, runs a local OCR backend (RapidOCR), groups
OCR boxes into rows, and offers a small helper to pick the highest-percentage
topic from a chart.

Design goals:
- Keep screenshots small and purpose-bound (not a full-page screenshot loop).
- Keep the provider swappable: replace RapidOCR with a VLM API when needed.
- Do not assume the answer: the planner still decides what to do with the text.
"""

from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Iterable


class RapidOCRBackend:
    """Lazy local OCR backend. Requires `rapidocr_onnxruntime`."""

    def __init__(self):
        self._engine = None

    def _ensure(self):
        if self._engine is None:
            try:
                from rapidocr_onnxruntime import RapidOCR
            except Exception as exc:  # pragma: no cover - env-specific
                raise RuntimeError(
                    "RapidOCR is not installed. Run: python -m pip install rapidocr_onnxruntime"
                ) from exc
            self._engine = RapidOCR()
        return self._engine

    def read(self, image_path: str | Path) -> list[dict]:
        engine = self._ensure()
        result, _elapse = engine(str(image_path))
        if not result:
            return []
        items = []
        seen = set()
        for row in result:
            box, text, score = row[0], str(row[1]), float(row[2])
            text = text.strip()
            if not text:
                continue
            xs = [float(p[0]) for p in box]
            ys = [float(p[1]) for p in box]
            key = (text, round(sum(xs) / len(xs) / 8), round(sum(ys) / len(ys) / 8))
            if key in seen:
                continue
            seen.add(key)
            items.append({
                "text": text,
                "score": round(score, 4),
                "box": [[round(float(x), 1), round(float(y), 1)] for x, y in box],
            })
        return items


def group_rows(items: Iterable[dict], y_tolerance: float = 16.0) -> list[str]:
    """Group OCR boxes into reading-order rows (top-to-bottom, left-to-right)."""
    prepared = []
    for item in items:
        box = item.get("box") or []
        if not box:
            continue
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        prepared.append({
            **item,
            "_cy": sum(ys) / len(ys),
            "_cx": sum(xs) / len(xs),
        })
    prepared.sort(key=lambda i: (i["_cy"], i["_cx"]))
    rows: list[list[dict]] = []
    for item in prepared:
        if rows and abs(item["_cy"] - sum(x["_cy"] for x in rows[-1]) / len(rows[-1])) <= y_tolerance:
            rows[-1].append(item)
        else:
            rows.append([item])
    return [" ".join(x["text"] for x in sorted(row, key=lambda i: i["_cx"])) for row in rows]


def extract_top_topic(lines: Iterable[str]):
    """Find the highest '+NN%' pair in chart OCR rows.

    Example row: "AI自动化 +42%" -> ("AI自动化", 42.0)
    This is only a helper for simple bar charts, not a general VLM reasoner.
    """
    best = None
    for line in lines:
        m = re.search(r"([A-Za-z\u4e00-\u9fff][A-Za-z0-9\u4e00-\u9fff\s]*?)\s*\+?\s*(\d+(?:\.\d+)?)\s*%", line)
        if not m:
            continue
        topic = m.group(1).strip()
        pct = float(m.group(2))
        if best is None or pct > best[1]:
            best = (topic, pct)
    return best


class SparseVision:
    """Screenshot only visual nodes, OCR them, and keep the evidence."""

    def __init__(self, backend=None, out_dir: str | Path | None = None):
        self.backend = backend or RapidOCRBackend()
        self.out_dir = Path(out_dir) if out_dir else None
        if self.out_dir:
            self.out_dir.mkdir(parents=True, exist_ok=True)

    def read_visual_nodes(self, page, snapshot: dict, only_ref: str | None = None) -> dict:
        """Return {"reads": [...], "lines": [...], "top_topic": "..."}.

        Each read has: ref, image, elapsed_s, items, lines.
        """
        visual_nodes = [n for n in snapshot.get("nodes", []) if n.get("visual")]
        if only_ref:
            visual_nodes = [n for n in visual_nodes if n.get("ref") == only_ref]
        reads = []
        all_lines: list[str] = []
        for n in visual_nodes:
            ref = n["ref"]
            if self.out_dir:
                image_path = self.out_dir / f"visual_{ref}.png"
            else:
                image_path = Path.cwd() / f"visual_{ref}.png"
            start = time.perf_counter()
            page.locator('[data-agent-ref="' + ref + '"]').screenshot(path=str(image_path))
            items = self.backend.read(image_path)
            elapsed = time.perf_counter() - start
            lines = group_rows(items)
            all_lines.extend(lines)
            reads.append({
                "ref": ref,
                "image": str(image_path),
                "elapsed_s": round(elapsed, 3),
                "items": items,
                "lines": lines,
            })
        top = extract_top_topic(all_lines)
        return {
            "reads": reads,
            "lines": all_lines,
            "top_topic": top[0] if top else None,
            "top_topic_pct": top[1] if top else None,
        }
