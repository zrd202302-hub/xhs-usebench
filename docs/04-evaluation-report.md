# XHS-UseBench 评测报告（2026-12-25；更新至 v0.3）

## 1. 一句话

围绕 AIHT 2027 课题 5.2，我们做了一个 18 题的本地 Web + Desktop 评测沙盒
（小红书内容运营场景），并实现「结构化快照优先 + Canvas 稀疏视觉兜底」的
Computer/Browser Use 引擎原型。已完成任务可解性、自动判定、MCP 接口和
视觉消融；并跑出一个**零样本 Qwen2.5-1.5B-Instruct 本地小模型基线（6/18）**。
随后用「一次技能规划 + 执行器连续执行 + 异常重规划」原型，把同一模型
提升到 **13/18（两次完整复跑一致，见 4.7）**。
再增加「新观察事件」后达到 **14/18（单次，见 4.8）**。
Harness Computer Use 完成了 T01、T04 两道题的**纯截图试点（2/2 视觉验证）**，
全量 18 题基线仍待执行。

## 2. 评测环境

- Windows，Microsoft Edge 145.0.3800.97（Playwright 1.63，headless）
- Python 3.14.2，Playwright sync API
- OCR：rapidocr_onnxruntime 1.2.3（仅 T08 使用）
- 被测页面：`benchmark/sandbox/` 静态本地站点，随机回环端口
- 状态保存：页面 localStorage；通过 `window.__xhs.getState()` 读取
- 视口：1280×900
- 任务重置：`/?scenario=<base|logged_out|dashboard_popup|search_popup|captcha|draft>`

## 3. 任务集

18 道任务（`benchmark/tasks.json`），每道题都有：场景、任务文字、成功判据、
`human_takeover_expected` 标记；判定器 `benchmark/evaluators.py` 根据状态
快照自动判分，不需要人工看录屏。

| 覆盖要求 | 任务 |
|---|---|
| 登录 / 人工接管 | T01、T02、T15 |
| 弹窗异常 | T03、T16 |
| 搜索 / 筛选 / 推理 | T04、T05、T06 |
| 多标签页 | T07 |
| Canvas / 视觉 Grounding | T08 |
| 常规表单 / 富文本 / 标签 | T09、T12、T14 |
| 草稿与发布 | T09、T10、T18 |
| 输入校验 / 错误恢复 | T11 |
| 上传 / 本地文件 | T13（HTML file input；原生 OS 文件对话框尚未覆盖） |
| 本地文本读取 | T17 |

## 4. 结果

### 4.1 脚本化 golden controller（可解性验证，不是 AI 基线）

| 指标 | 结果 |
|---|---:|
| 通过率 | **18/18（100%）** |
| 总时长（逐题计时求和） | 9.7 s |
| 动作数 | 68 |
| 快照数 | 90 |
| 视觉读图次数 | 1 |
| OCR 读图时间 | 约 2.3 s（仅 T08） |

证据：`benchmark/results/golden_engine_20261225_170835_summary.md` 与对应 jsonl。

### 4.2 无视觉消融（同一脚本控制流，禁用 Canvas OCR）

| 指标 | 完整混合 | 无视觉 |
|---|---:|---:|
| 通过率 | 18/18 | **17/18** |
| 总时长 | 9.7 s | 6.9 s |
| 动作数 | 68 | 63 |
| 快照数 | 90 | 85 |
| 视觉读图次数 | 1 | 0 |
| 唯一失败 | — | **T08** |

证据：`benchmark/results/golden_engine_20261225_170949_summary.md`。

T08 的答案是首页 Canvas 图表里的 `AI自动化 +42%`（`AI工具 +30%`，
`AI编程 +18%`，`AI绘画 +12%`）。禁用 OCR 后，结构化快照的 page text 不含
这些数字，T08 无法完成。

### 4.3 其他验证

- `smoke_test.py`：8 组核心路径全部通过
- `golden_paths.py`：18/18 标准答案路径通过
- 结构化自测（不使用 data-testid/CSS 选择器）：T01、T05、T06、T09、
  T11、T13、T14 通过；确认 T08 是视觉缺口
- T08 稀疏视觉：只截 1 张 Canvas 局部图，OCR 得到 4 行，选出 `AI自动化`，
  结构化完成发布，T08 通过（OCR 约 2.3s）
- MCP：官方 MCP Client 启动 14 个工具；T09 通过 fill/click 完成；T08 通过
  `browser_read_visual` → 结构化发布 → 判定通过

### 4.4 本地小模型基线（零样本 Qwen2.5-1.5B-Instruct）

这是一个真实的模型 planner 基线（不是 golden controller）：
Qwen2.5-1.5B-Instruct，CPU float32，无微调，greedy，max_new_tokens=96，
每任务最多 12 步；使用紧凑快照 + 单一 JSON 动作 prompt，没有全页截图。
模型上下文长度 32,768 token。

| 指标 | 结果 |
|---|---:|
| 通过率 | **6/18（33.3%）** |
| 通过任务 | T01、T02、T03、T04、T15、T18 |
| LLM 轮次（总） | 162 |
| 总 token（prompt+completion） | 184,202 |
| 最大单次 prompt token | 1,493 |
| 生成耗时（总） | 1,174.2 s |
| 端到端耗时（总） | 1,256.1 s |
| 动作统计 | click 96、fill 60、select 5、click_visual 1 |
| 失败停止原因 | 全部为 max_steps（没有 JSON 解析失败） |

证据：`benchmark/results/llm_baseline_20261225_173031_summary.md` 与对应 jsonl。

读法：

- 6/18 是**未微调的 1.5B 零样本**在 12 步预算下的成绩，不代表最终混合引擎
  的上限；它说明“小模型零样本”还远不够稳，需要更好的路由/prompt/微调。
- 所有 prompt ≤1,493 token，远低于 24K；完全没有上下文超限问题。
- T08 中模型点击了 Canvas 节点（触发一次 `click_visual`，OCR 返回
  `top_topic=AI自动化`），但后续仍没完成发布；**视觉被触发不等于任务通过**。
- 典型失败：在 compose 页把按钮当 textbox 填、循环加标签但不提交、
  多步搜索/筛选后迷失目标。这些错误正是 tool schema 修复和 planner 训练
  的改进方向。

### 4.5 Harness Computer Use 截图试点（2 题）

当前会话 CUA 的窗口 accessibility tree 在地址栏导航后仍停留在旧页面，
因此只用**截图 + 坐标 click/typeText**完成两个简单任务：

| task | 动作数 | 动作耗时 | 结果 |
|---|---:|---:|---|
| T01 二维码登录（人工接管） | 1 | 2.126 s | 进入工作台，截图确认 |
| T04 搜索「AI工具」笔记 | 3 | 6.427 s | 搜索：AI工具 · 共 13 条，截图确认 |

合计 2/2 视觉确认、4 个动作、约 8.6 秒（不含导航加载）。这不是 18 题
全量基线，没有 token 测量，也没有用 evaluator 自动判定；见
`benchmark/results/cua_baseline_pilot_20261225.md` 和 `cua_t0*` 截图。

### 4.6 高层技能层（skill layer，脚本化验证）

`engine/skills.py` 把找控件、填表、等待、确认发布、人工接管等例行操作
封装成语义技能，例如 `search(...)`、`compose(...)`、`publish()`、
`read_visual_topic()`。`benchmark/skill_plans.py` 用这些技能写出 18 条
确定性计划，`benchmark/run_skill_plans.py` 实测 **18/18**：

| 指标 | golden（ref 级） | skill plan（语义级） |
|---|---:|---:|
| 通过 | 18/18 | **18/18** |
| 上层动作 | 68 primitive actions | 36 次技能调用（平均 2.0 / 题） |
| 底层动作 | 68 | 76 |
| 快照 | 90 | 108 |
| 总时长 | 9.7 s | 12.6 s |
| 视觉读图 | 1 | 1 |

读法：技能层把上层决策数从 68 个底层动作压到 36 个语义调用（其中 2 次是
`search` 内部自动 `expand_results`），但**不是加速或模型成绩**；底层动作
反而略多（通过 UI 导航 + 重新定位控件）。它的价值是让 planner 选“意图与
参数”，不是逐按钮猜，且关键写操作与人工接管契约可复用、可测试。见
`docs/10-skill-layer.md` 与 `benchmark/results/skill_plans_20261225_185419_summary.md`。

### 4.7 事件驱动技能规划原型 V2（真实 1.5B，13/18）

19:27 的全量运行（`benchmark/results/event_driven_baseline_20261225_192710_summary.md`）：
模型看技能菜单 + 状态摘要，一次输出最多 8 步的技能计划；`XhsSkills` 连续
执行，不再每个技能都问模型。仅当技能报错、计划耗尽或提前 done 但判据未过
时，带着执行历史重规划（每任务最多 3 次 planner 调用）。**不给 evaluator
判据，不给 DOM 节点表**。模型 Qwen2.5-1.5B-Instruct，CPU float32，无微调，
greedy，max_new_tokens=320。

| 指标 | 旧：ref-level 步进式 | 新：事件驱动技能规划 V2 |
|---|---:|---:|
| 通过 | 6/18（33.3%） | **13/18（72.2%）** |
| LLM 轮次 | 162 | **29**（−82.1%） |
| 总 token | 184,202 | **32,193**（−82.5%） |
| 最大 prompt token | 1,493 | 1,482 |
| 生成耗时 | 1,174.2 s | **509.5 s** |
| 端到端（逐题和） | 1,256.1 s | **603.6 s** |

旧 6 题全部保留，新增通过 T05、T07、T09、T12、T14、T16、T17；
仍失败 T06、T08、T10、T11、T13。29 次调用 = 18 次初始规划 + 11 次重规划；
10 题一次调用就通过（另外 T07、T15、T18 各需要 1 次唤醒）。
19:44 的第二次完整复跑同样 13/18、29 次调用、32,193 token，且逐题通过、
调用数、token 完全一致；两次均 greedy，耗时仅 509.5→512.7 s 抖动。

**口径**：这是**组合改动**（技能层 + 计划一次 + 异常重规划 + prompt 重写 +
输出上限 96→320）的两次一致运行，不能全部归因于“事件驱动”单一因素；
prompt 也根据同一 18 题失败迭代过，两次均为 greedy 同构重放，且没有完整 Watcher
（目前事件是 skill 失败/计划耗尽，不是 DOM MutationObserver）。13/18 仍
低于 18 题 90% 线（17/18）。详见 `docs/12-event-driven-baseline.md`。

### 4.8 事件驱动 V4：新观察事件让 T08 通过，14/18

19:57 的运行（`benchmark/results/event_driven_baseline_20261225_195707_summary.md`）：
`read_visual_topic` 第一次成功返回 `top_topic=AI自动化` 时，暂停当前旧计划
余下的步骤，把新观察写入下一轮 prompt 再规划（`new_observation_top_topic`）。
仍不泄露 evaluator 判据。

| 指标 | 旧 ref-level | V2（两次一致） | **V4（本次）** |
|---|---:|---:|---:|
| 通过 | 6/18 | 13/18 | **14/18（77.8%）** |
| LLM 调用 | 162 | 29 | **28** |
| 总 token | 184,202 | 32,193 | **30,602** |
| 最大 prompt | 1,493 | 1,482 | 1,482 |
| 生成耗时 | 1,174.2 s | 509.5 s | **435.2 s** |
| 端到端 | 1,256.1 s | 603.6 s | **534.1 s** |

V4 与 V2 相比**除 T08 外 17 题逐题一致**；T08：3 次调用 / 3,843 token /
FAIL → 2 次 / 2,252 token / PASS。仍失败：T06、T10、T11、T13。V4 仅一次
运行（V2 已验证两次一致），仍属组合改动，不是单变量消融；完整细节见
`docs/13-event-driven-v4.md`。

V4.1（20:10，当前代码）修复两处引擎问题后全量复跑：每次 snapshot 前清除
旧 `data-agent-ref`（避免重复 ref 的 strict-mode 崩溃）、`done` 但 evaluator
未过时改为重新规划（之前实现直接停止，与文档不符）。结果仍 **14/18**，
通过题集一致；LLM 调用 30、token 33,042、唤醒 12（T11 多尝试 2 轮）。
其余 17 题与 V4 完全一致；此次耗时 817.3s，受主机负载影响明显，不能与上次
534.1s 直接比较。

**预算消融 V4.2**（`--max-rounds 2`，20:26 实测，`...202612_summary.md`）：
同样 **14/18**、通过题集一致，但 LLM 调用 30→**26**、token 33,042→**27,559**、
最大 prompt 1,482→1,310、唤醒 12→8。减少的 4 次调用全部来自原本失败的
4 题，不影响通过题；T08 的初始计划 + 1 次新观察重规划仍刚好 2 次。
从 V4.1 轨迹截断推导：plan-once 无重规划为 10/18、18 次调用、17,839 token；
异常重规划本身贡献 +3 题（T07、T15、T18），新观察事件再 +1 题（T08）。
这是推导不是单独全量运行；完整表见 `docs/14-budget-ablation.md`。

### 4.10 原生桌面槽 XHS-Desktop-Smoke（D01/D02，脚本化 2/2）

为补 Web-only 缺口，新增独立的 Windows 原生桌面 smoke：C# WinForms
「XHS 桌面便签」窗口，通过 `pywinauto` 的 UIA backend 找 `txtTitle`/`txtBody`/
`chkAutoSave`/`btnSave`，状态写 JSON 后自动判定（未点保存不会产生状态文件）。

21:22 实测 **2/2 PASS**，3.1s，7 次 UIA 操作（D01 3、D02 4）。该 2 题
**独立于 18 题 Web 榜单**，是脚本化 smoke，不是 LLM baseline；因此成绩仍
写 15/18（Web），不要把 2/2 与 15/18 相加成 17/20 的 AI 成绩。
仍缺原生文件对话框/跨应用、桌面 LLM baseline 与 macOS AX。见
`docs/17-native-desktop.md`。

### 4.9 V5：新增 `upload_cover` 技能，T13 通过，15/18

20:39 的全量运行（`benchmark/results/event_driven_baseline_20261225_203934_summary.md`）：
在技能菜单加入 `upload_cover(path)`（调用 role=fileupload 的「封面图」控件），
没有增加规则提示长度；同一 `max_rounds=2`。T13 从失败（2 次/2,265 token）
变为 1 次调用/1,070 token 通过。

| 指标 | V4.2 | **V5** |
|---|---:|---:|
| 通过 | 14/18 | **15/18（83.3%）** |
| LLM 调用 | 26 | **25** |
| 总 token | 27,559 | **26,716** |
| 最大 prompt | 1,310 | 1,341 |
| 唤醒 | 8 | 7 |
| 端到端 | 694.8 s | 597.7 s |

新增 T13，未丢失旧通过题；仍失败 T06、T10、T11。V5 两次完整复跑逐题一致
（15/18、25 次调用、26,716 token），仍是组合改动
且无 held-out；完整细节见 `docs/15-upload-skill-v5.md`。

## 5. 观察与解释

1. 在自建沙盒里，绝大多数任务可以通过**紧凑结构化快照 + ref 动作**完成，
   不需要逐步全屏截图。18 道题共有 90 次结构化快照；只有 T08 需要 1 次
   视觉读图。
2. T08 证明“结构化-only”会漏题：Canvas 的文案不进入 page text，必须走
   视觉。**视觉调用是完全按需的**，没有变为全页截图循环。
3. 人工接管可被建模为可测的状态：扫码登录写入 `humanEvents: qr_login`，
   验证码写入 `humanEvents: captcha`；两者都可作为通过判据。
4. 写操作校验可通过状态差判断：草稿/已发布笔记列表、`lastPublishedId`、
   `cover` 与 tags；点击“发布”本身不代表通过。

## 6. 有效性与局限

**必须明确的局限：**

- 两个 18/18（golden、skill plan）都是**写死的脚本化控制流**的结果，
  不是 AI 自主决策，不能当作模型能力或“超过基线”的证据。
- golden paths / smoke / MCP 都是**单次运行**，没有多次重复与方差。
- golden 的 LLM 轮次/Token 为 0；本地 1.5B baseline 已测量 162 轮、
  184,202 token，以及最大 prompt 1,493 token。
- 小模型基线是零样本 Qwen2.5-1.5B-Instruct、CPU；旧 ref-level baseline 6/18
  （单次），事件驱动原型 V2 13/18（两次复跑逐题一致）。两者不是单变量消融；
  尚未做 prompt 过拟合检查或 24K 满上下文实验。
- 沙盒是合成环境，不是真实小红书；真实平台 Cookie、账号与隐私数据
  未进入公开评测集。
- T13/T17 使用了 Playwright 的 `set_input_files` / 读取本地文本，覆盖了
  HTML file input 与本地文件读取，但**尚未覆盖 Windows UIA / macOS
  Accessibility 的真实原生文件对话框**；官方“跨桌面/网页”要求还需要补。
- 未覆盖真实网络故障、限流、多账号长期会话、真实桌面 UIA 跨应用场景。
- 只做了同一 controller 的“有/无视觉”消融，还未做纯视觉循环基线与
  结构化-only 基线的完整对比。

## 7. 下一步（需要完成）

1. **真实 Harness Computer Use 基线**：已完成 T01/T04 的 2 题截图试点；
   全量 18 题、自动判定、Token 与人工接管统计仍待执行。
2. **模型 planner**：旧 ref-level zero-shot 1.5B 6/18；已做事件驱动技能
  规划原型 V4 14/18（V2 两次复跑一致，V4 单次）。下一步是 skills-only 控制对照、
   失败 schema 约束，以及完整 Watcher。
3. **消融补齐**：用纯截图/OCR 的 visual-only 基线对照（目前只做了
   structured+vision 与 structured-only）。
4. **多次重复与失败分析**：每任务 3 次，记录方差与典型错误。
5. 开源打包（GitHub + 魔搭互链）、评测报告最终版、Demo 视频。

## 8. 复现

```powershell
cd E:\harness\super-QMT\aiht2027-5.2
python -m pip install -r engine/requirements.txt
python benchmark/tests/smoke_test.py
python benchmark/tests/golden_paths.py
python engine/tests/test_structured_driver.py
python engine/tests/test_visual_fallback.py
python engine/tests/test_mcp_server.py
python engine/tests/test_skill_layer.py
python benchmark/run_benchmark.py --controller golden
python benchmark/run_benchmark.py --controller golden_no_vision
python benchmark/run_skill_plans.py
python benchmark/run_llm_baseline.py --tasks T01,T02,T03,T04,T05,T06,T07,T08,T09,T10,T11,T12,T13,T14,T15,T16,T17,T18 --max-steps 12
python benchmark/run_event_driven_baseline.py --max-rounds 3
```

结果字段说明（每条 JSONL record）：

```
run_id, task_id, title, categories, scenario, controller, passed, detail,
evidence, duration_ms, actions, action_counts, snapshots, gotos,
vision_reads, vision_elapsed_s, human_events, error
```
