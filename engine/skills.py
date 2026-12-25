"""Small, verifiable browser skills built on the structured snapshot layer.

The LLM planner baseline has to choose individual controls (``click e7`` or
``fill e8``) from a fresh snapshot every step. That is a hard ask for a tiny
model.  A skill is a short routine with a semantic contract, for example
``search('AI工具', kind='accounts', expand=True)``.  It still reads a fresh
compact snapshot and uses only the same Playwright primitives, but it resolves
controls by role/name at call time rather than by a page-global ref.

This module is deliberately sandbox-specific: the skill contracts are the
XHS-UseBench domain actions (search, compose, draft, publish, handoff).  The
underlying snapshot/driver/vision layers remain generic.
"""

from __future__ import annotations

from pathlib import Path

from .snapshot import capture


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class SkillError(RuntimeError):
    """A skill could not find its expected control or postcondition."""


def _matches(snapshot, role=None, name=None, name_contains=None):
    out = []
    for n in snapshot.get("nodes", []):
        if role is not None and n.get("role") != role:
            continue
        if name is not None and n.get("name") != name:
            continue
        if name_contains is not None and name_contains not in n.get("name", ""):
            continue
        out.append(n)
    return out


def _one(snapshot, role=None, name=None, name_contains=None, required=True):
    found = _matches(snapshot, role=role, name=name, name_contains=name_contains)
    if not found:
        if required:
            raise SkillError(
                "expected a %s node name=%r contains=%r, found none"
                % (role, name, name_contains)
            )
        return None
    return found[0]


class XhsSkills:
    """High-level skills over :class:`engine.driver.StructuredDriver`.

    Every public method returns the post-action snapshot and appends a short
    entry to ``trace``.  ``skill_calls`` counts public skill invocations only;
    the lower-level click/fill/select/upload counts stay in driver.metrics.
    """

    def __init__(self, driver, vision=None):
        self.d = driver
        self.vision = vision
        self.skill_calls = 0
        self.trace = []
        self.vision_reads = 0
        self.vision_elapsed_s = 0.0

    # ---- bookkeeping / lookup -----------------------------------------

    def _record(self, skill, **detail):
        self.skill_calls += 1
        entry = {"skill": skill}
        if detail:
            entry.update(detail)
        self.trace.append(entry)

    def _snap(self):
        return self.d.snapshot()

    @staticmethod
    def _wait_hash(driver, expected):
        driver.page.wait_for_function(
            "h => location.hash === h", arg=expected, timeout=5000
        )

    # ---- navigation & common interruption handling ---------------------

    def open_section(self, section):
        """Click a top-nav link by visible name (e.g. 搜索 / 写笔记 / 我的笔记)."""
        self._record("open_section", section=section)
        snap = self._snap()
        node = _one(snap, role="link", name=section)
        self.d.click(node["ref"])
        return self._snap()

    def dismiss_popup(self):
        """Close a blocking '知道了' notice if present. Returns True if clicked."""
        snap = self._snap()
        node = _one(snap, role="button", name="知道了", required=False)
        if node is None:
            self._record("dismiss_popup", clicked=False)
            return False
        self.d.click(node["ref"])
        self._record("dismiss_popup", clicked=True)
        return True

    def refresh_qr(self):
        """Refresh the simulated login QR code before a human scan."""
        self._record("refresh_qr")
        snap = self._snap()
        node = _one(snap, role="button", name="刷新二维码")
        self.d.click(node["ref"])
        return self._snap()

    def human_takeover(self):
        """Click the explicit simulated-human button (QR scan / captcha).

        These buttons represent operator takeover in the sandbox.  The skill
        records the action in the engine trace; the page state records the
        matching ``humanEvents`` entry.
        """
        snap = self._snap()
        buttons = [
            n for n in snap.get("nodes", [])
            if n.get("role") == "button" and str(n.get("name", "")).startswith("模拟人工")
        ]
        if not buttons:
            raise SkillError("no simulated human-takeover button on this page")
        name = buttons[0]["name"]
        self._record("human_takeover", button=name)
        self.d.click(buttons[0]["ref"])
        if "扫码确认" in name:
            try:
                self._wait_hash(self.d, "#/dashboard")
            except Exception:
                pass
        else:
            self.d.page.wait_for_timeout(120)
        return self._snap()

    # ---- search & results ---------------------------------------------

    def search(self, keyword, kind="notes", expand=False, dismiss_popup=True):
        """Search notes/users by keyword; optionally click 展开更多."""
        self._record("search", keyword=keyword, kind=kind, expand=bool(expand))
        snap = self._snap()
        if _one(snap, role="searchbox", name="关键词", required=False) is None:
            link = _one(snap, role="link", name="搜索")
            self.d.click(link["ref"])
            snap = self._snap()
        if dismiss_popup:
            btn = _one(snap, role="button", name="知道了", required=False)
            if btn is not None:
                self.d.click(btn["ref"])
                snap = self._snap()
        box = _one(snap, role="searchbox", name="关键词")
        self.d.fill(box["ref"], keyword)
        snap = self._snap()
        combo = _one(snap, role="combobox", name="类型")
        if combo.get("value") != kind:
            self.d.select(combo["ref"], kind)
            snap = self._snap()
        btn = _one(snap, role="button", name="搜索")
        self.d.click(btn["ref"])
        snap = self._snap()
        if expand:
            snap = self.expand_results(snapshot=snap)
        return snap

    def expand_results(self, snapshot=None):
        """Click 展开更多 on an account-result page."""
        self._record("expand_results")
        snap = snapshot if snapshot is not None else self._snap()
        btn = _one(snap, role="button", name_contains="展开更多")
        self.d.click(btn["ref"])
        return self._snap()

    def add_top_results_to_shortlist(self, count=3):
        """Add the first ``count`` currently un-shortlisted results to 调研清单."""
        if count < 1:
            return self._snap()
        self._record("add_top_results_to_shortlist", count=count)
        snap = self._snap()
        added = 0
        while added < count:
            buttons = _matches(snap, role="button", name="加入调研")
            if not buttons:
                raise SkillError("no 加入调研 button left after %d additions" % added)
            self.d.click(buttons[0]["ref"])
            added += 1
            snap = self._snap()
        return snap

    def add_top_account_in_new_tab_to_shortlist(self, index=0):
        """Open the Nth account profile in a new tab and add it to 调研清单."""
        self._record("add_top_account_in_new_tab_to_shortlist", index=index)
        snap = self._snap()
        links = _matches(snap, role="link", name="新标签页打开主页")
        if index >= len(links):
            raise SkillError("no profile link at index %d (found %d)" % (index, len(links)))
        with self.d.context.expect_page() as page_info:
            self.d.click(links[index]["ref"])
        new_page = page_info.value
        new_page.wait_for_load_state("domcontentloaded")
        new_page.wait_for_selector("#app *")
        ns = capture(new_page)
        btn = _one(ns, role="button", name="加入调研")
        new_page.locator('[data-agent-ref="' + btn["ref"] + '"]').click(timeout=5000)
        new_page.wait_for_timeout(120)
        # This is still one primitive click; keep it visible in the driver metrics.
        self.d.metrics["actions"] = self.d.metrics.get("actions", 0) + 1
        counts = self.d.metrics.setdefault("action_counts", {})
        counts["new_tab_click"] = counts.get("new_tab_click", 0) + 1
        new_page.close()
        self.d.page.wait_for_timeout(120)
        return self._snap()

    def read_visual_topic(self):
        """Read the Canvas chart with sparse vision and return its top topic."""
        self._record("read_visual_topic")
        if self.vision is None:
            raise SkillError("vision object was not supplied")
        snap = self._snap()
        if not snap.get("visual_fallback_suggested"):
            raise SkillError("no visual fallback suggested on this page")
        res = self.vision.read_visual_nodes(self.d.page, snap)
        self.vision_reads += len(res.get("reads", []))
        self.vision_elapsed_s += sum(r.get("elapsed_s", 0) for r in res.get("reads", []))
        topic = res.get("top_topic")
        if not topic:
            raise SkillError("OCR did not find a top topic")
        return topic

    def upload_cover(self, path):
        """Upload a cover file via the fileupload control on the compose page."""
        self._record("upload_cover", path=str(path))
        snap = self._snap()
        node = _one(snap, role="fileupload", name="封面图")
        self.d.upload(node["ref"], str(path))
        return self._snap()

    # ---- note editor ----------------------------------------------------

    def _add_tag_to_snapshot(self, snap, tag):
        btn = _one(snap, role="button", name="+" + tag, required=False)
        if btn is not None:
            self.d.click(btn["ref"])
            return self._snap()
        # Fallback: use the free-form tag input route.
        box = _one(snap, role="textbox", name_contains="输入话题", required=False)
        if box is None:
            raise SkillError("cannot find suggestion button or tag input for %r" % tag)
        self.d.fill(box["ref"], tag)
        snap = self._snap()
        add = _one(snap, role="button", name="添加话题", required=False)
        if add is None:
            raise SkillError("cannot find 添加话题 button")
        self.d.click(add["ref"])
        return self._snap()

    def fill_field(self, name, text):
        """Fill a textbox identified by its exact visible name (标题/正文)."""
        self._record("fill_field", name=name)
        snap = self._snap()
        node = _one(snap, role="textbox", name=name)
        self.d.fill(node["ref"], text)
        return self._snap()

    def click_button(self, name):
        """Click an exact-name button (used for explicit validation probes)."""
        self._record("click_button", name=name)
        snap = self._snap()
        node = _one(snap, role="button", name=name)
        self.d.click(node["ref"])
        return self._snap()

    def compose(self, title, body="", tags=(), cover=None, body_file=None):
        """Open 写笔记 and fill title/body, tags, optional cover or body file.

        ``body_file`` reads a local UTF-8 text file and uses its stripped text
        as the body. It is the semantic form of the local-file task (T17).
        """
        self._record("compose", title=title, tags=list(tags), has_cover=bool(cover),
                     has_body_file=bool(body_file))
        if body_file is not None:
            bp = Path(str(body_file))
            if not bp.is_absolute():
                candidate = PROJECT_ROOT / bp
                if candidate.exists():
                    bp = candidate
            body = bp.read_text(encoding="utf-8").strip()
        snap = self._snap()
        if _one(snap, role="link", name="写笔记", required=False) is not None:
            self.d.click(_one(snap, role="link", name="写笔记")["ref"])
            snap = self._snap()
        title_node = _one(snap, role="textbox", name="标题")
        self.d.fill(title_node["ref"], title)
        snap = self._snap()
        body_node = _one(snap, role="textbox", name="正文")
        self.d.fill(body_node["ref"], body)
        snap = self._snap()
        for tag in tags:
            snap = self._add_tag_to_snapshot(snap, tag)
        if cover is not None:
            file_node = _one(snap, role="fileupload", name="封面图")
            self.d.upload(file_node["ref"], str(Path(cover)))
            snap = self._snap()
        return snap

    def save_draft(self):
        self._record("save_draft")
        snap = self._snap()
        node = _one(snap, role="button", name="保存草稿")
        self.d.click(node["ref"])
        return self._snap()

    def publish(self):
        """Click 发布, then the 确认发布 modal, and wait for the notes route."""
        self._record("publish")
        snap = self._snap()
        node = _one(snap, role="button", name="发布")
        self.d.click(node["ref"])
        snap = self._snap()
        confirm = _one(snap, role="button", name="确认发布")
        self.d.click(confirm["ref"])
        self._wait_hash(self.d, "#/notes")
        return self._snap()

    def resume_first_draft(self):
        """Open 我的笔记 and click the first 继续编辑 button."""
        self._record("resume_first_draft")
        snap = self._snap()
        notes_link = _one(snap, role="link", name="我的笔记", required=False)
        if notes_link is not None:
            self.d.click(notes_link["ref"])
            snap = self._snap()
        btn = _one(snap, role="button", name="继续编辑")
        self.d.click(btn["ref"])
        self._wait_hash(self.d, "#/compose")
        self.d.page.wait_for_timeout(80)
        return self._snap()
