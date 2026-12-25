"""Compact DOM / accessibility snapshot for the Computer Use engine.

The snapshot is intentionally NOT the raw HTML. It exposes a short list of
visible interactive/structural nodes with stable-to-the-snapshot refs, plus a
clipped page text. The planner can then call driver.click(ref) etc.

This is the "structured" half of the hybrid engine. Canvas/visual-only nodes
remain opaque on purpose (role='canvas') and should trigger sparse visual
fallback.
"""

from __future__ import annotations


SNAPSHOT_JS = r"""
(maxText) => {
  const MAX_TEXT = maxText || 8000;
  const selector = [
    'a[href]', 'button', 'input', 'select', 'textarea', 'canvas',
    '[role]', '[contenteditable="true"]',
    'h1', 'h2', 'h3', 'h4'
  ].join(',');

  function visible(el) {
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return false;
    const st = window.getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || Number(st.opacity) === 0) return false;
    return true;
  }

  function labelFor(el) {
    if (el.labels && el.labels.length) return (el.labels[0].innerText || '').trim();
    if (el.id) {
      const l = document.querySelector('label[for="' + el.id.replace(/"/g, '\\"') + '"]');
      if (l) return (l.innerText || '').trim();
    }
    return '';
  }

  function roleFor(el) {
    const explicit = el.getAttribute('role');
    if (explicit) return explicit;
    const tag = el.tagName.toLowerCase();
    if (tag === 'a') return 'link';
    if (tag === 'button') return 'button';
    if (tag === 'select') return 'combobox';
    if (tag === 'textarea') return 'textbox';
    if (tag === 'canvas') return 'canvas';
    if (/^h[1-6]$/.test(tag)) return 'heading';
    if (tag === 'input') {
      const t = (el.getAttribute('type') || 'text').toLowerCase();
      if (t === 'search') return 'searchbox';
      if (t === 'file') return 'fileupload';
      if (t === 'checkbox' || t === 'radio') return t;
      if (t === 'submit' || t === 'button') return 'button';
      return 'textbox';
    }
    if (el.isContentEditable) return 'textbox';
    return 'generic';
  }

  function nameFor(el, role) {
    let name = el.getAttribute('aria-label') || '';
    if (!name) name = labelFor(el);
    if (!name) name = el.getAttribute('placeholder') || el.getAttribute('title') || '';
    if (!name && (role === 'button' || role === 'link' || role === 'heading')) {
      name = (el.innerText || el.textContent || '').trim().replace(/\s+/g, ' ');
    }
    return name.replace(/\s+/g, ' ').slice(0, 120);
  }

  const nodes = [];
  let refCount = 0;
  // Refs belong to exactly one snapshot. Old/hidden elements can survive a
  // React-style re-render in the DOM and keep their previous data-agent-ref;
  // clear them before assigning the next refs so locators never match 2 nodes.
  document.querySelectorAll('[data-agent-ref]').forEach(el => el.removeAttribute('data-agent-ref'));
  for (const el of document.querySelectorAll(selector)) {
    if (!visible(el)) continue;
    const role = roleFor(el);
    const tag = el.tagName.toLowerCase();
    if (tag === 'h4') continue; // keep the snapshot small: h1-h3 only
    const ref = 'e' + (++refCount);
    el.setAttribute('data-agent-ref', ref);
    const r = el.getBoundingClientRect();
    const node = {
      ref: ref,
      role: role,
      name: nameFor(el, role),
      bbox: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]
    };
    if (role === 'textbox' || role === 'searchbox') {
      const value = el.isContentEditable ? el.innerText : (el.value || '');
      if (value) node.value = String(value).slice(0, 400);
    }
    if (tag === 'select') {
      node.value = el.value;
      node.options = Array.from(el.options).map(o => ({ value: o.value, text: (o.textContent || '').trim() }));
    }
    if (tag === 'input' && (el.type === 'checkbox' || el.type === 'radio')) node.checked = !!el.checked;
    if (tag === 'input' && el.type === 'file') node.files = Array.from(el.files || []).map(f => f.name);
    if (el.disabled) node.disabled = true;
    if (role === 'heading') node.level = Number(tag.slice(1)) || 2;
    if (tag === 'canvas') node.visual = true;
    nodes.push(node);
  }

  const active = document.activeElement;
  const focused = active && active.getAttribute ? active.getAttribute('data-agent-ref') : null;
  let text = (document.body && document.body.innerText) ? document.body.innerText : '';
  text = text.replace(/\n{3,}/g, '\n\n').trim();
  const clipped = text.length > MAX_TEXT;
  if (clipped) text = text.slice(0, MAX_TEXT) + '\n…[truncated]';

  return {
    url: location.href,
    title: document.title,
    viewport: { width: window.innerWidth, height: window.innerHeight },
    nodes: nodes,
    text: text,
    text_clipped: clipped,
    has_canvas: !!document.querySelector('canvas'),
    canvas_count: document.querySelectorAll('canvas').length,
    focused_ref: focused || null
  };
}
"""


def capture(page, max_text: int = 8000) -> dict:
    """Return a compact snapshot for the current page.

    The snapshot has already been serialised by Playwright into plain Python
    dict/list types, so it can be logged or sent to a planner directly.
    """
    snap = page.evaluate(SNAPSHOT_JS, max_text)
    # Add a convenience flag for the planner. Canvas means a visual-only
    # surface exists; structured tools cannot read its pixels.
    snap["visual_fallback_suggested"] = bool(snap.get("has_canvas"))
    return snap


def compact_text(snapshot: dict) -> str:
    """A human/LLM-readable rendering of a snapshot for prompts and logs."""
    lines = [
        f"URL: {snapshot.get('url','')}",
        f"TITLE: {snapshot.get('title','')}",
        "NODES:",
    ]
    for n in snapshot.get("nodes", []):
        bits = [n.get("ref", ""), n.get("role", ""), repr(n.get("name", ""))]
        if "value" in n:
            bits.append("value=" + repr(str(n["value"])[:80]))
        if "options" in n:
            bits.append("options=" + ",".join(str(o.get("value")) + ":" + str(o.get("text")) for o in n["options"]))
        if n.get("disabled"):
            bits.append("disabled")
        lines.append(" ".join(bits))
    if snapshot.get("has_canvas"):
        lines.append(f"CANVAS: {snapshot.get('canvas_count')} visual-only node(s) – needs sparse visual fallback")
    lines.append("TEXT:")
    lines.append(snapshot.get("text", "")[:2500])
    return "\n".join(lines)
