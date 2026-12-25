# 课题 5.2 报名提案 v1（可直接粘贴）

> 位置：报名表的「为什么选择这个课题？以及你的初步提案」
> 状态：已根据我们实际完成的基准和引擎原型更新；提交前只需补 GitHub/主页链接等个人信息。

## 报名表速填

- 主选课题：**5.2 高速高精度桌面与浏览器混合执行引擎（Computer / Browser Use）**
- 备选课题：5.1 低并发模型下的事件驱动 Personal Agent 框架与高频信号处理
- 所在学校/公司：待填（可用“独立开发者”）
- Title：`独立开发者 / 技术负责人`
- 团队：2 人（技术负责人 + 小红书运营）
- 是否需要组队：否（已有 2 人）

## 可直接粘贴的报名文本

课题 5.2 要解决的是 Computer / Browser Use 的核心矛盾：纯视觉截图循环慢、贵、上下文膨胀，纯 DOM/无障碍树又有 Canvas、自绘控件、动态弹窗等盲区。我们希望做一套结构化优先、稀疏视觉兜底的混合执行引擎，并用可复现的任务集验证它，而不是只做一个能跑通的演示。

我目前用 Harness 的 Computer Use 跑通了一条真实的小红书运营链路：打开浏览器 → 人工扫码登录 → 搜索并对标账号 → 写笔记 → 发布。实际使用中已经遇到几个典型问题：扫码登录和验证码必须人工接管；发布需要核验是否真的成功；富文本/弹窗容易定位失败；每一步全屏截图会带来较高延迟和 Token 消耗；临时指令驱动的流程很难复现和度量。

围绕这个课题，我们已先完成了一套本地评测沙盒 XHS-UseBench：18 道可自动判定的任务，覆盖扫码登录、搜索与筛选、多标签页、Canvas 读图、富文本换行与 emoji、文件上传、空标题校验、弹窗异常、验证码人工接管、草稿与发布结果验证。每条任务都有明确场景、任务文字、成功判据和 `human_takeover_expected` 标记；评测不依赖人工看录屏，直接按浏览器状态判定。

引擎原型方面，已实现：① 紧凑的 DOM/无障碍快照（可见交互节点带 ref、role、name、value、options、bbox）；② ref-based 动作驱动（click/fill/select/upload 等）；③ MCP Server 封装，可被外部 Agent 调用；④ 仅在 Canvas 等视觉节点截图，用本地 OCR 读取内容并完成 T08 的端到端流程（只截 1 张图，约 2.3 秒）。我们用脚本化标准控制流验证过：18 题全部可解（18/18，总时长约 9.7 秒，68 个动作、90 次快照、1 次视觉读图）。这是可解性与工程自测，不是 AI 模型基线。

我们也已经跑出两个真实（非脚本）试点：本地 Qwen2.5-1.5B-Instruct 零样本 planner 在 18 题上通过 6/18（162 轮、184,202 token，最大 prompt 1,493 token，远低于 24K）；Harness Computer Use 的纯截图试点通过 T01 扫码与 T04 搜索两题（2/2，4 个动作、约 8.6 秒）。前者说明“小模型零样本”还远不够稳，后者说明纯视觉适合简单任务，但全量 18 题与 token 统计仍待完成。

接下来计划：补齐真实 Harness Computer Use 的 18 题全量基线，记录通过率、LLM 轮次、耗时、Token、人工接管和失败类型；再针对 1.5B 的失败模式做 few-shot/微调与 prompt 路由改进，做纯视觉/纯结构化/混合三条路线的消融对比。目标是让结构化视图在 24K 上下文小模型上稳定运行，显著降低交互轮次和 Token，同时保证写操作真实成功、异常时可靠交还人工。最终按官方要求把引擎、单元测试、评测任务集、报告、复现脚本和 Demo 同步开源到 GitHub 与魔搭社区。

我这边是计算机网络专业出身、偏技术实现，已经做了多轮 Harness Computer Use 实操和上面的基准/引擎原型；队友做小红书运营，能提供真实的任务场景、验收标准和失败案例。我们想探索的问题是：如何把 DOM/A11y 压成小模型看得懂的上下文；什么时候应该触发视觉、视觉预算怎么控；写操作怎样做结果校验；人机接管怎样设计成可测试的协议；以及同一套引擎如何跨表单、跨编辑器、跨桌面/网页迁移。

## 如果需要更短的版本

我目前用 Harness Computer Use 跑通了小红书运营链路（人工扫码登录 → 搜对标账号 → 写笔记 → 发布），发现了纯视觉成本高、纯 DOM 有 Canvas/富文本盲区、写操作可能假成功、临时流程不可复现的问题。我们已搭建 18 题可自动判定的本地沙盒 XHS-UseBench，并做出结构化快照 + ref 动作驱动 + MCP Server + Canvas 稀疏 OCR 的引擎原型（脚本化控制流验证 18/18；仅 1 次视觉读图）。下一步用真实 Harness 跑基线并做纯视觉/纯结构化/混合的消融，目标是在 24K 小模型上降低轮次与 Token、保证写操作可验证与人工可接管，最终双开源引擎、任务集、评测报告和 Demo。希望把真实运营场景里的失败案例，做成一套可复用的混合 Computer Use 引擎。

## 已有工程证据（可写进补充材料）

- `benchmark/tasks.json`：18 道可自动判定任务，6 个场景
- `benchmark/tests/golden_paths.py`：18/18 条标准路径通过
- `benchmark/run_benchmark.py`：runner，输出 JSONL 与 summary
- `engine/snapshot.py`：紧凑 DOM/A11y 快照
- `engine/driver.py`：ref-based 动作驱动
- `engine/vision.py`：Canvas 局部截图 + RapidOCR，T08 通过，OCR 约 2.3s
- `engine/mcp_server.py`：14 个 MCP 工具，真实 MCP Client 下 T08/T09 通过
- `benchmark/results/golden_engine_20261225_170835_summary.md`：18/18，9.7s，68 动作，90 快照，1 次视觉读图
- `benchmark/results/llm_baseline_20261225_173031_summary.md`：Qwen2.5-1.5B 零样本 6/18，162 轮，184,202 token
- `benchmark/results/cua_baseline_pilot_20261225.md`：Harness CUA 截图试点 T01/T04 2/2

## 提交前还需要确认

1. GitHub 仓库 / ModelScope 主页链接
2. 报名表里「所在学校/公司」「Title」怎么填
3. 队友姓名与分工（用于团队信息）
4. 个人邮箱、手机号、微信号（你自己填）

> 注意：18/18 是脚本化 golden controller 的结果，不能当作 AI 模型的成绩；6/18 是零样本 Qwen2.5-1.5B-Instruct 的真实小模型基线；Harness CUA 只有 T01/T04 的 2 题截图试点，全量 18 题、Token 和自动判定仍待补。

---

## 报名后进展（2026-12-25 晚间补充；不改动上方已提交文本）

- 18 题 Web 基准未改；另新增 2 道原生 Windows 桌面 smoke 题（WinForms + UIA，
  D01/D02，脚本化 2/2），目前共 **20 个任务 = 18 Web + 2 Desktop**。
- 真实 **Qwen2.5-1.5B-Instruct 零样本**从旧 ref-level 基线 **6/18**，提升到
  事件驱动技能规划 **V5 15/18（83.3%）**，且两次完整复跑逐题一致：
  25 次 LLM 调用（旧 162）、26,716 token（旧 184,202）、最大 prompt 1,341
  （旧 1,493）、7 次唤醒。
- 机制：紧凑 DOM/A11y 快照 + XhsSkills 语义技能 + 一次技能计划 → 执行器连续
  执行 → 技能失败/计划耗尽/新观察事件才重规划；补 `upload_cover` 后 T13 通过。
  这是组合改动、prompt 按同一 18 题迭代过，无 held-out；仍失败 T06/T10/T11。
- 预算消融：`--max-rounds 2` 把调用从 30 降到 26/token 33,042→27,559，通过
  仍 14/18；V5 在 max_rounds=2 下 15/18。
- 有 62 秒中文旁白 Demo、流程图、完整报告与 v0.5 release zip；GitHub 仓库/魔搭
  项目页、全量真实 Harness 18 题基线、3 分钟完整版 Demo 仍待完成。
- 最新入口：`docs/19-submission-readiness.md`（提交就绪清单）、`docs/16-release-notes-v0.3.md`、
  `docs/15-upload-skill-v5.md`、`benchmark/results/event_driven_baseline_20261225_211259_summary.md`。
