# Hybrid engine · structured-first 第一层

`engine/` 是 5.2 的执行引擎草稿。

## 当前结构

- `snapshot.py`
  - 从当前页面提取**紧凑 DOM / 无障碍快照**
  - 返回 visible interactive/structural nodes：ref、role、name、value、options、bbox
  - 仅保留可见节点；Canvas 节点带 `visual: true`（沙盒里的 Canvas
    使用 `role: img` 作为无障碍语义），并设置
    `visual_fallback_suggested: true`
  - 带 clipped 的 page text（默认 8000 字符）
- `driver.py`
  - Playwright 驱动：`goto`、`snapshot`、`click`、`fill`、`select`、
    `upload`、`press`、`screenshot`、`state`
  - 所有动作只接受快照给出的 ref（`data-agent-ref`），不需要 XPath/CSS
- `vision.py`
  - `SparseVision.read_visual_nodes(page, snapshot)`：只对 `visual: true`
    的节点截图（T08 只截 1 张 Canvas 图，不做全页截图循环）
  - `RapidOCRBackend`：本地 OCR（`rapidocr_onnxruntime`）
  - `group_rows` / `extract_top_topic`：把 OCR 框拼成行，并从柱状图行中
    找出最高百分比
- `mcp_server.py`
  - 通过 stdio 暴露 MCP 工具给外部 Agent
  - 内置启动本地沙盒；Playwright 的同步对象固定跑在一个专用线程里
  - 14 个工具：`browser_start`、`browser_goto`、`browser_snapshot`、
    `browser_click`、`browser_fill`、`browser_select`、`browser_upload`、
    `browser_press`、`browser_screenshot`、`browser_read_visual`、
    `browser_state`、`browser_evaluate`、`benchmark_list_tasks`、
    `benchmark_start_task`
- `llm_planner.py`
  - `LocalQwenPlanner`：本地 Qwen2.5-1.5B-Instruct（CPU、float32、无微调）
  - 把 task + 紧凑快照（只展示可交互节点 + page text）渲染成 prompt，
    每一步只允许一个 JSON 动作
  - `benchmark/run_llm_baseline.py`：真实小模型 baseline runner，统计
    prompt/completion token、LLM 轮次、耗时、视觉调用
- `skills.py`
  - `XhsSkills`：把搜索、展开、写笔记、保存草稿、发布确认、新标签页、
    人工接管等例行操作封装为语义技能
  - 每次调用重新取快照、按 role/name 定位，不依赖旧 ref；记录
    `skill_calls` / `trace` / `vision_reads`
  - `benchmark/skill_plans.py` + `benchmark/run_skill_plans.py`：
    18 条确定性技能计划的验证（18/18，36 次技能调用；不是 AI 基线）
- `skill_planner.py`
  - 技能级 planner 的 prompt、计划解析与 dispatch
  - `benchmark/run_skill_llm_baseline.py`：skill-step 单步基线（T09 pilot 失败）
  - `benchmark/run_event_driven_baseline.py`：一次计划 + 连续执行 +
    技能失败/计划耗尽时重规划（真实 1.5B 13/18，单次）

## 为什么是“结构化优先”

纯视觉每步截图导致上下文膨胀、速度慢、Token 高；纯结构化在 Canvas、
自绘控件、动态弹窗等场景有盲区。当前实现：

- 默认只给 planner 约数 KB 的快照与节点表；
- `snapshot()['visual_fallback_suggested']` 为 true 时，才应该调用视觉
  provider（下一步实现）对局部截图读图；
- 写操作（发布、删除、提交）应在执行前要求人工确认或由 planner 复核。

## 用法示例

```python
from engine.driver import StructuredDriver
from engine.snapshot import compact_text

with StructuredDriver(headless=True) as d:
    d.goto("http://127.0.0.1:8765/?scenario=base#/search")
    snap = d.snapshot()
    print(compact_text(snap))
    node = d.find(snap, role="searchbox")
    d.fill(node["ref"], "AI工具")
    # take a new snapshot after re-render, then continue
```

## 下一步

- 把 snapshot 渲染成发送给规划模型的 prompt；
- 加视觉 provider：仅在 canvas / 结构化失败时发局部截图；
- 将 driver 封装成 MCP server；
- 用该 driver 跑 18 题，记录通过率、轮次、耗时、Token、人工接管和失败类型；
- 与纯视觉循环基线做消融比较。

## 当前验证

```powershell
python engine/tests/test_structured_driver.py
python engine/tests/test_visual_fallback.py
python engine/tests/test_mcp_server.py
python engine/tests/test_skill_layer.py
```

2026-12-25 实测（只通过 snapshot ref，不使用 data-testid/CSS 选择器）：

- 通过：T01、T05、T06、T09、T11、T13、T14
- T08 已端到端通过稀疏视觉：快照发现 canvas（`visual_fallback_suggested`），
  只截该节点 1 张图，OCR 读成
  `AI自动化 +42% / AI工具 +30% / AI编程 +18% / AI绘画 +12%`，
  自动选出 `AI自动化`，再用结构化动作发布，自动判定 T08 通过（截图→OCR 约 2.2s）
- 说明：整个测试是**人工指定的控制流**（脚本 planner），作用是验证
  snapshot + driver + OCR action space；不是 AI 模型的自主解题基线。

安装依赖：`python -m pip install -r engine/requirements.txt`
本地小模型 planner 额外依赖：`python -m pip install -r engine/requirements-llm.txt`
（权重放 `.models/Qwen2.5-1.5B-Instruct`，已 gitignore，不提交）

## 作为 MCP Server 使用

```powershell
python engine/mcp_server.py          # stdio transport
$env:AIHT_HEADLESS="0"               # 可选：打开有界面的浏览器
```

外部 Agent 的典型调用顺序：

1. `benchmark_start_task(task_id)` 或 `browser_goto("/?scenario=base#/dashboard")`
2. `browser_snapshot()` 拿带 ref 的节点
3. `browser_click(ref)` / `browser_fill(ref, text)` / `browser_select(ref, value)` /
   `browser_upload(ref, path)`
4. 如果 snapshot 的 `visual_fallback_suggested == true`，调用
   `browser_read_visual()`（只截 Canvas 节点）
5. `browser_evaluate(task_id)` 看是否通过

2026-12-25 MCP 实测：14 个工具可列出；在官方 MCP Client 下通过
`benchmark_start_task` → `browser_fill`/`browser_click` → `browser_evaluate`
完成 T09；用 `browser_read_visual` → 结构化发布 → 判定通过 T08。

## Runner 实测（脚本 golden controller）

```powershell
python benchmark/run_benchmark.py --controller golden
```

2026-12-25：18/18 通过，总时长约 9.7 秒，68 动作，90 快照，1 次视觉读图。
Driver 的 metrics 包含 `actions/action_counts/snapshots/gotos/artifact_screenshots/elapsed_s`。
golden controller 使用 snapshot ref + OCR 完成全部任务，用于证明 action space 足够
解决题目；**不是 AI 自主基线**。
