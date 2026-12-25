# XHS-UseBench

AIHT 2027 课题 5.2 的本地评测基准：**小红书内容运营场景下的 Web + Desktop Computer Use**。

这不是真实小红书，也不包含真实账号数据；它是一个可重置、可复现、可自动判定的本地沙盒。

## 快速开始

```powershell
# 1) 启动沙盒（任意静态 HTTP 服务器都可以）
python -m http.server 8765 --bind 127.0.0.1 --directory benchmark/sandbox

# 2) 浏览器打开
http://127.0.0.1:8765/?scenario=base
```

`?scenario=` 会重置并加载一个场景：

| scenario | 初始状态 |
|---|---|
| `base` | 已登录、搜索/写笔记/发布均可用 |
| `logged_out` | 停在扫码登录页 |
| `dashboard_popup` | 首页带新功能提示弹窗 |
| `search_popup` | 搜索页带筛选提示弹窗 |
| `captcha` | 第一次搜索会触发安全验证 |
| `draft` | 草稿箱里有一篇《我的AI工具清单（草稿）》 |

运行中状态保存在当前浏览器 localStorage。页面暴露：

```js
window.__xhs.getState()   // 读取完整 JSON 状态，用于自动判定
window.__xhs.reset('base')
```

## 任务

18 道任务在 [`tasks.json`](tasks.json)。每条包含：

- `id` / `title`
- `categories`（覆盖的官方要求类别）
- `scenario`（起始场景）
- `instruction`（给 Agent 的任务文字）
- `success_criteria`（可自动判定）
- `human_takeover_expected`（是否必须发生人工接管）

覆盖矩阵：

| 官方要求 | 任务 |
|---|---|
| 常规表单 / 写操作 | T09、T13、T14、T18 |
| 复杂 DOM / 富文本 | T12 |
| Canvas / 自绘 UI / 视觉 Grounding | T08（必须读首页 Canvas 图表才能答对） |
| 多标签页 | T07 |
| 弹窗异常 | T03、T16 |
| 验证码 / 人工接管 | T01、T02、T15 |
| 输入校验 / 错误恢复 | T11 |
| 本地文件 + 网页 | T13（HTML file input 上传）、T17（读本地文本）——原生 OS 文件对话框尚未覆盖 |
| 搜索 / 筛选 / 推理 | T04、T05、T06 |
| 草稿、编辑、发布、验证 | T09、T10、T18 |
| 登录 / 会话 | T01、T02 |

## 自动判定

[`evaluators.py`](evaluators.py) 接收 `window.__xhs.getState()` 返回的 JSON，输出 `passed / detail / evidence`。

```powershell
# 对一个状态快照执行全部检查
python benchmark/evaluate.py --all path/to/state.json

# 单独检查一个任务
python benchmark/evaluate.py T06 path/to/state.json

# 从 stdin 直接读（便于 runner 管道）
Get-Content state.json -Raw | python benchmark/evaluate.py T06 -
```

状态关键字段：

- `loggedIn` / `humanEvents`（`qr_login`、`captcha`）
- `flags.qrRefreshCount`、`flags.searchExpanded`、`flags.searchPopupDismissed`、`flags.dashboardPopupDismissed`
- `lastSearch`（`{query, type}`）、`searchHistory`
- `shortlist`（账号 id 列表）
- `drafts` / `notes` / `lastPublishedId`
- `events`（`validation_error`、`new_tab_opened` 等）
- `composer`（当前编辑区）

## 验证

```powershell
# 冒烟测试：核心交互
python benchmark/tests/smoke_test.py

# 18 条标准答案路径：验证每道题可解、判定器正确
python benchmark/tests/golden_paths.py
```

2026-12-25 实测结果：

- `smoke_test.py`：8 组核心路径全部通过
- `golden_paths.py`：18/18 通过

**Golden path 是出题方的可解性验证，不是 AI 基线结果。** 真正的基线还需要用 Harness Computer Use / 纯视觉循环 / 结构化路由分别跑这 18 题，并记录：

```
task_id, run_id, success, llm_rounds, step_count, token_estimate,
human_takeover_count, takeover_reason, failure_type, duration_ms,
false_success, model, screenshot_path
```

## 目录

```
benchmark/
  README.md
  tasks.json            # 18 道任务定义
  evaluators.py         # 自动判定器
  evaluate.py           # 判定 CLI
  sandbox/              # 本地沙盒（静态 HTML/JS/CSS）
  fixtures/             # cover.png、note.txt
  tests/
    smoke_test.py
    golden_paths.py
  artifacts/            # 冒烟测试截图
```

## 与官方 5.2 的对应

官方要求参考 [`../docs/00-official-5.2.md`](../docs/00-official-5.2.md)。

当前基准已覆盖：

- 15–30 个可复现任务：18 个
- 正常表单、复杂 DOM、Canvas/自绘 UI、多标签、弹窗异常、文件上传、本地文本读取
- **缺口：原生 OS 文件对话框/Windows UIA 等真正跨桌面操作尚未覆盖**
- 人工接管：扫码登录、验证码
- 写操作校验：发布确认、空标题、草稿与已发布状态
- 自动判定：不用看录屏，直接按状态判定

仍待补充（下一步）：

- 用真实的 Harness Computer Use 跑一遍 18 题，产出基线数据
- 记录 LLM 轮次、耗时、Token、人工接管次数的 runner
- 增加歧义/失败案例（例如重复发布、误点、网络错误）与更大任务量
- 录屏、评测报告、可复现脚本、最终提交

## Runner 与指标

`run_benchmark.py` 会对每个 task 重置场景、执行 controller、计时、调用
`evaluators.evaluate` 并把每条记录写入 JSONL + summary.md。

```powershell
python benchmark/run_benchmark.py --controller golden
python benchmark/run_benchmark.py --controller golden --tasks T08,T09
```

2026-12-25 的 `golden` 结果（脚本化标准控制流，**不是 AI 模型基线**）：

- 18/18 通过
- 总时长约 9.7 秒
- 68 个动作、90 次快照、1 次视觉读图
- 记录：[golden_engine_20261225_170835_summary.md](results/golden_engine_20261225_170835_summary.md)

每条 record 当前字段：

```
run_id, task_id, title, categories, scenario, controller, passed, detail,
evidence, duration_ms, actions, action_counts, snapshots, gotos,
vision_reads, vision_elapsed_s, human_events, error
```

Runner 还没有 LLM 轮次和 Token 字段；这两项需要接入真实 Agent 的用量
统计后填入 `tokens` / `llm_rounds`。`golden` 是零 LLM 调用的脚本控制器。

### 无视觉消融

```powershell
python benchmark/run_benchmark.py --controller golden_no_vision
```

同一套脚本控制流禁用 Canvas OCR 后：**17/18 通过，只有 T08 失败**；总时长
6.9 秒、63 动作、85 快照、0 次视觉读图。这量化了“为什么需要稀疏视觉”：
仅靠结构化文本，无法读出 Canvas 里的 `AI自动化 +42%`。

记录：[golden_engine_20261225_170949_summary.md](results/golden_engine_20261225_170949_summary.md)

> 两个结果都是脚本化 controller；无视觉消融只用于验证覆盖缺口，不是
> 纯视觉/混合大模型的性能对比。
