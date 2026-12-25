"""End-to-end MCP test: spawn engine/mcp_server.py as a real stdio MCP server."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = ROOT / "engine" / "mcp_server.py"


def find_node(snap, role=None, name=None, name_contains=None):
    out = []
    for n in snap.get("nodes", []):
        if role and n.get("role") != role:
            continue
        if name is not None and n.get("name") != name:
            continue
        if name_contains is not None and name_contains not in n.get("name", ""):
            continue
        out.append(n)
    if len(out) != 1:
        raise AssertionError(f"expected one node {role}/{name}/{name_contains}, got {len(out)}")
    return out[0]


def decode(result):
    if getattr(result, "is_error", False):
        raise AssertionError("MCP tool returned is_error: " + str(result))
    text = result.content[0].text
    return json.loads(text)


async def main():
    from mcp import Client, StdioServerParameters

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["AIHT_HEADLESS"] = "1"
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=env, cwd=str(ROOT))

    async with Client(params) as client:
        listed = await client.list_tools()
        names = [t.name for t in listed.tools]
        print("MCP tools:", len(names))
        assert "browser_snapshot" in names and "browser_read_visual" in names and "browser_evaluate" in names

        started = decode(await client.call_tool("browser_start", {}))
        print("browser_start ->", started["base_url"], "headless", started["headless"])

        # ---- T09 via MCP tools only -------------------------------------
        p = decode(await client.call_tool("benchmark_start_task", {"task_id": "T09"}))
        assert p["ok"] and p["task"]["id"] == "T09"
        p = decode(await client.call_tool("browser_goto", {"path": "/?scenario=base#/compose"}))
        snap = p["snapshot"]
        title = find_node(snap, role="textbox", name="标题")
        p = decode(await client.call_tool("browser_fill", {"ref": title["ref"], "text": "AI工具提效笔记"}))
        snap = p["snapshot"]
        body = find_node(snap, role="textbox", name="正文")
        p = decode(await client.call_tool("browser_fill", {"ref": body["ref"], "text": "用AI工具整理选题，一条流程搞定。"}))
        snap = p["snapshot"]
        tag = find_node(snap, role="button", name="+AI工具")
        p = decode(await client.call_tool("browser_click", {"ref": tag["ref"]}))
        snap = p["snapshot"]
        save = find_node(snap, role="button", name="保存草稿")
        p = decode(await client.call_tool("browser_click", {"ref": save["ref"]}))
        ev = decode(await client.call_tool("browser_evaluate", {"task_id": "T09"}))
        assert ev["passed"], ev
        print("PASS MCP T09 -", ev["detail"])

        # ---- T08 via MCP tools: canvas -> OCR -> structured publish ------
        p = decode(await client.call_tool("benchmark_start_task", {"task_id": "T08"}))
        snap = p["snapshot"]
        assert snap["has_canvas"] and snap["visual_fallback_suggested"]
        vis = decode(await client.call_tool("browser_read_visual", {}))
        print("MCP visual lines:", vis["lines"])
        assert vis["top_topic"] == "AI自动化", vis
        assert len(vis["reads"]) == 1

        p = decode(await client.call_tool("browser_goto", {"path": "/?scenario=base#/compose"}))
        snap = p["snapshot"]
        p = decode(await client.call_tool("browser_fill", {
            "ref": find_node(snap, role="textbox", name="标题")["ref"], "text": "本周热词观察"
        }))
        snap = p["snapshot"]
        p = decode(await client.call_tool("browser_fill", {
            "ref": find_node(snap, role="textbox", name="正文")["ref"],
            "text": "从图表里找到增长最快的话题，用来做今天的选题。"
        }))
        snap = p["snapshot"]
        p = decode(await client.call_tool("browser_click", {
            "ref": find_node(snap, role="button", name="+AI自动化")["ref"]
        }))
        snap = p["snapshot"]
        p = decode(await client.call_tool("browser_click", {
            "ref": find_node(snap, role="button", name="发布")["ref"]
        }))
        snap = p["snapshot"]
        p = decode(await client.call_tool("browser_click", {
            "ref": find_node(snap, role="button", name="确认发布")["ref"]
        }))
        ev = decode(await client.call_tool("browser_evaluate", {"task_id": "T08"}))
        assert ev["passed"], ev
        print("PASS MCP T08 -", ev["detail"])

        print("\nMCP END-TO-END TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())
