# 魔搭 AI 公开赛 2027 · 课题 5.2

**高速高精度桌面与浏览器混合执行引擎（Computer / Browser Use）**

方向五 · Personal Agent｜出题方：Simplex AI（Linger）｜Mentor：张博、宾俊文

**开源交付**：[GitHub 仓库](https://github.com/zrd202302-hub/xhs-usebench) ｜ [魔搭创空间](https://modelscope.cn/studios/DSHopenAI/xhs-usebench)

## 一句话定位

把现有的 Harness Computer Use 小红书流程，升级为**结构化感知为主、稀疏视觉兜底、可复现评测**的桌面/浏览器混合执行引擎。

> 不是去参赛「能不能用 AI 涨粉」，而是证明「Agent 能不能高速、准确地完成桌面和浏览器任务，并在需要时把控制权交还给人」。

## 比赛关键事实

| 项目 | 内容 |
|---|---|
| 所属方向 | 方向五 · Personal Agent |
| 课题 | 5.2 高速高精度桌面与浏览器混合执行引擎（Computer / Browser Use） |
| 报名截止 | 2027-01-10 18:00（北京时间） |
| 队伍 | 1–3 人，可单人；不限学历、资历、机构 |
| 官方建议团队 | 2–3 人（系统/浏览器工程 + 多模态 Grounding/评测） |
| 评测集 | 15–30 个可复现的 Web + Desktop 任务 |
| 核心指标 | 任务通过率 ≥90%（或显著可复现提升）、LLM 交互轮次、端到端耗时、Token、人工接管准确率 |
| 模型约束 | 紧凑视图需能在 24K 上下文小模型上稳定运行 |
| 最终交付 | GitHub + 魔搭社区同步开源的引擎、测试、评测报告、Demo 视频 |
| 官方 5.2 详情 | https://yinchao-ms-aiht2027.ms.show/5.2.html |
| 赛事主页 | https://yinchao-ms-aiht2027.ms.show/ |
| 报名入口 | https://modelscope.cn/events/455/signup |

## 当前团队与分工

- **我（技术负责人）**：引擎实现、任务基准、评测、开源交付。
- **运营队友**：任务场景、验收标准、失败案例、内容质量判断、Demo 脚本与场景素材。
- **可选第三人**：浏览器/桌面自动化，或 VLM Grounding / 评测工程。

运营队友的「3 天几千粉、几千播放」是运营目标，**不是课题 5.2 的评分标准**。5.2 只看任务通过率、交互轮次、耗时、Token、人工接管与可复现性。流量波动不能用来判断引擎是否成功。

## 可直接复用的已有资产

工作区已有 `xhs-ai-benchmark-20261222/`，先不重建，从中抽取：

- 小红书对标账号、对标笔记样本（如 `其他/对标笔记样本.csv`）
- 账号诊断与选题报告
- 发布记录、自有笔记数据、失败案例
- 已跑通的 Harness Computer Use 小红书操作流程：打开浏览器 → 人工扫码登录 → 找对标用户 → 写笔记 → 发布

这些只作为**场景与任务定义**的真实来源。公开评测集使用沙盒/合成页面，不放真实账号 Cookie 或个人隐私。

## 已落地的项目文件

- [benchmark/README.md](benchmark/README.md)：XHS-UseBench 18 题评测基准运行说明
- [benchmark/tasks.json](benchmark/tasks.json)：18 道可自动判定任务定义
- [benchmark/heldout_tasks.json](benchmark/heldout_tasks.json)：7 道 held-out 泛化任务（H01–H07，与主集分开计分）
- [benchmark/sandbox/](benchmark/sandbox)：本地沙盒站点
- [benchmark/evaluators.py](benchmark/evaluators.py)：状态自动判定器
- [benchmark/desktop_tasks.json](benchmark/desktop_tasks.json)：2 道原生 Windows 桌面任务（D01/D02）
- [docs/17-native-desktop.md](docs/17-native-desktop.md)：原生 WinForms/UIA 桌面任务说明
- [engine/snapshot.py](engine/snapshot.py)：紧凑 DOM/无障碍快照
- [engine/driver.py](engine/driver.py)：ref-based Playwright 动作驱动
- [engine/vision.py](engine/vision.py)：Canvas 局部截图 + RapidOCR 稀疏视觉兜底
- [engine/mcp_server.py](engine/mcp_server.py)：stdio MCP Server（14 个浏览器/基准工具）
- [engine/llm_planner.py](engine/llm_planner.py)：Qwen2.5-1.5B 本地 planner
- [benchmark/run_benchmark.py](benchmark/run_benchmark.py)：逐题重置、计时、判定并输出 JSONL/摘要的 runner
- [docs/01-proposal-v1.md](docs/01-proposal-v1.md)：可直接粘贴的报名提案
- [docs/03-signup-checklist.md](docs/03-signup-checklist.md)：报名表逐项清单
- [docs/04-evaluation-report.md](docs/04-evaluation-report.md)：评测报告（v0.1 → v0.3 结果与局限）
- [docs/05-demo-video-script.md](docs/05-demo-video-script.md)：3 分钟 Demo 分镜
- [docs/18-narrated-demo-v04.md](docs/18-narrated-demo-v04.md)：62 秒带中文旁白 Demo（含 v0.4 真实结果段）
- [docs/19-submission-readiness.md](docs/19-submission-readiness.md)：最终提交就绪清单（逐项对照官方要求）
- [docs/20-heldout-generalization.md](docs/20-heldout-generalization.md)：7 道未参与 prompt 调优的 held-out 泛化检查（V5 为 3/7）
- [docs/07-progress-summary.md](docs/07-progress-summary.md)：已完成/缺口/阻塞汇总
- [docs/09-planner-experiments.md](docs/09-planner-experiments.md)：planner v2 的实验（含负结果）
- [docs/10-skill-layer.md](docs/10-skill-layer.md)：高层技能层与 18 题技能级验证
- [docs/11-event-driven-flow.md](docs/11-event-driven-flow.md)：步进式 vs 事件驱动混合执行的流程对比
- [docs/12-event-driven-baseline.md](docs/12-event-driven-baseline.md)：事件驱动技能规划原型 V2（真实 1.5B 13/18）
- [docs/13-event-driven-v4.md](docs/13-event-driven-v4.md)：新观察事件让 T08 通过，真实 1.5B 14/18
- [docs/14-budget-ablation.md](docs/14-budget-ablation.md)：预算消融与事件贡献（V4.2，max_rounds=2，14/18）
- [docs/15-upload-skill-v5.md](docs/15-upload-skill-v5.md)：`upload_cover` 技能让 T13 通过，V5 15/18
- [docs/16-release-notes-v0.3.md](docs/16-release-notes-v0.3.md)：v0.3 发行说明（成绩、入口、边界）
- [engine/skills.py](engine/skills.py)：XhsSkills 语义技能
- [engine/skill_planner.py](engine/skill_planner.py)：技能级 planner prompt / 计划解析 / 技能 dispatch
- [benchmark/skill_plans.py](benchmark/skill_plans.py)：18 条确定性技能级计划
- [benchmark/run_llm_baseline.py](benchmark/run_llm_baseline.py)：Qwen2.5-1.5B 零样本 planner 基线 runner
- [benchmark/run_event_driven_baseline.py](benchmark/run_event_driven_baseline.py)：plan-once + 异常重规划原型 runner（V5 15/18）
- [benchmark/results/llm_baseline_20261225_173031_summary.md](benchmark/results/llm_baseline_20261225_173031_summary.md)：真实小模型基线 6/18
- [benchmark/results/cua_baseline_pilot_20261225.md](benchmark/results/cua_baseline_pilot_20261225.md)：Harness CUA 纯截图试点（T01/T04）
- [benchmark/artifacts/demo_draft.mp4](benchmark/artifacts/demo_draft.mp4)：49 秒 Demo 草稿（字幕，无旁白）
- [benchmark/artifacts/demo_v04_narrated.mp4](benchmark/artifacts/demo_v04_narrated.mp4)：62 秒带中文旁白 Demo（保留早期草稿并补 v0.4 结果）
- [scripts/build_narrated_demo.py](scripts/build_narrated_demo.py)：Windows SAPI 旁白 + ffmpeg 合成脚本
- [scripts/record_demo.py](scripts/record_demo.py)：Demo 重录脚本（Playwright 视频 + ffmpeg）

## 当前状态与下一步（2026-12-25 晚）

- 已确认报名 5.2；本地评测、引擎原型、复现脚本与报告已同步到 v0.3。
- 当前最佳真实模型结果：**Qwen2.5-1.5B，V5 15/18、两次完整复跑逐题一致、
  25 次 LLM 调用、26,716 token**（`--max-rounds 2`）。
- 原生桌面槽：**XHS-Desktop-Smoke D01/D02 = 2/2**（pywinauto UIA 脚本化 smoke，
  独立于 18 题 Web 榜单；尚无 LLM baseline）。
- 对照：旧 ref-level 步进式 6/18；脚本化 golden 18/18；无视觉消融 17/18；
  Harness CUA 纯截图试点 2/2（仅 T01/T04，不是全量基线）。

**还没完成 / 待推进**

0. **Held-out 泛化**：已新增 7 道不参与 prompt 调优的题。V5 在主集
   15/18，但在 held-out 仅 **3/7**；失败集中在技能名/kind 误选、已有草稿
   新建成重复草稿、空标题校验路径不可达。详见 `docs/20-heldout-generalization.md`。
   这 7 题先冻结，后续调 prompt 需另建 dev 集并重跑两边。
1. **开源交付（已完成）**：GitHub 仓库 + 魔搭创空间已于 2026-12-25 发布，见文首“开源交付”。
2. **全量真实 Harness Computer Use 18 题基线**：目前只有 2 题截图试点与 token 缺口。
3. **原生桌面任务（已补 2 题，仍不完整）**：已加 WinForms/UIA 的 D01/D02
   （2/2 脚本化 smoke）；仍缺原生文件对话框/跨应用任务、桌面 LLM baseline。
4. **完整 Watcher**：现有事件是 skill 失败、计划耗尽、premature_done、新观察
   （read_visual 的 top_topic），还没有 DOM MutationObserver / dialog 监听的完整实现。
5. **单变量消融 / held-out**：V5 是组合改动，prompt 按同一 18 题迭代过。
6. **3 分钟完整版 Demo**：已有 62 秒带旁白 Demo（v0.4，含真实结果段），仍需扩到 3 分钟最终版。

**复现最佳结果**

```powershell
python benchmark/run_event_driven_baseline.py --max-rounds 2
python benchmark/run_desktop_bench.py
```

结果应与 `benchmark/results/event_driven_baseline_20261225_211259_summary.md`
（或首轮 `...203934_summary.md`）逐题一致。

## 进度

- [x] 确定课题：5.2
- [x] 建项目骨架与官方要求整理
- [x] 本地小红书沙盒（登录/搜索/写笔记/上传/发布/异常）
- [x] 18 道任务 + 自动判定器 + golden paths 全通过
- [x] 结构化快照 + ref 动作驱动，通过 7 道结构化自测并确认 T08 视觉缺口
- [x] 稀疏视觉兜底：单个 Canvas 截图 OCR，T08 端到端通过（约 2.2s）
- [x] MCP Server：stdio 14 工具，真实 MCP Client 端到端 T08/T09 通过
- [x] Runner：golden controller 经引擎 18/18 通过（9.7s、68 动作、90 快照、1 次视觉）
- [x] 无视觉消融：禁用 OCR 17/18，仅 T08 失败（证明 Canvas 需要视觉兜底）
- [x] v0.1 评测报告 + 49 秒 Demo 草稿（6 段字幕画面）
- [x] 真实小模型基线：Qwen2.5-1.5B-Instruct 零样本 6/18（162 轮、184,202 token、最大 prompt 1,493）
- [x] Harness Computer Use 截图试点：T01/T04 2/2（4 动作、约 8.6s；非全量基线）
- [x] 高层技能层：`XhsSkills`，18 题技能级验证 18/18（36 次技能调用；脚本化，不是 AI 成绩）
- [x] 事件驱动技能规划原型 V2：真实 Qwen2.5-1.5B **13/18**、29 次 LLM 调用、32,193 token（两次完整复跑一致，组合改动）
- [x] 事件驱动 V4/V4.1：增加新观察事件并修引擎两处 bug，**14/18**、30 次 LLM 调用、33,042 token（V4.1 全量复跑）
- [x] 事件驱动 V4.2 推荐预算：`--max-rounds 2`，仍 **14/18**、26 次 LLM 调用、27,559 token
- [x] 事件驱动 V5：补 `upload_cover` 技能，**15/18**、25 次 LLM 调用、26,716 token（两次完整复跑逐题一致）
- [x] 原生桌面槽：WinForms/UIA 的 D01/D02 2/2（脚本化 smoke，独立于 Web 榜）
- [x] 带中文旁白 Demo：62 秒（v0.4 结果段 + 原 49 秒草稿），见 docs/18
- [x] 报名提案 v1（根据实际基准+引擎进展写）
- [x] 完成报名（用户 2026-12-25 18:26 左右报告成功；待补成功截图）
- [x] Baseline 评测（golden、无视觉、Qwen1.5B 步进式、事件驱动 V5）
- [x] 混合引擎 MVP（快照/视觉/MCP/XhsSkills/事件驱动 planner）
- [x] 最终开源交付：GitHub 仓库 + 魔搭创空间已上线（2026-12-25）
