# 项目进度与缺口（2026-12-25 19:30 左右）

## 已经完成

- 课题选择：5.2 高速高精度桌面与浏览器混合执行引擎（Computer / Browser Use）
- 报名 Proposal v1（`docs/01-proposal-v1.md`）+ 报名清单
- XHS-UseBench：18 道可自动判定任务、6 个场景、`evaluators.py`
- 全本地小红书沙盒（登录/扫码、搜索、展开、调研清单、写笔记、富文本、标签、
  上传、发布确认、草稿、校验、弹窗、验证码）
- 结构引擎：紧凑 DOM/A11y 快照 + ref 动作驱动 + 稀疏 OCR（T08）
- MCP Server：14 个工具，真实 MCP Client 下 T08/T09 通过
- Runner：golden 18/18（9.7s、68 动作、90 快照、1 次视觉）；
  无视觉消融 17/18（仅 T08 失败）
- 本地小模型真实基线：Qwen2.5-1.5B-Instruct zero-shot 6/18；
  162 轮、184,202 token、max prompt 1,493 token
- 事件驱动技能规划原型 V2（真实 1.5B，两次复跑逐题一致）：**13/18**、29 次 LLM 调用、
  32,193 token、最大 prompt 1,482；旧 6 题全部保留，新增 T05/T07/T09/T12/T14/T16/T17
- 事件驱动 V4（新增“新观察事件”，单次）：**14/18**（77.8%）、28 次 LLM 调用、
  30,602 token、生成 435.2 s；T08 新通过，其余 17 题与 V2 逐题一致；
  仍失败 T06、T10、T11、T13
- 事件驱动 V4.1（修复旧 ref 清理 + premature_done 重规划，全量复跑）：
  **仍 14/18**、30 次 LLM 调用、33,042 token；通过题集同 V4；T11 多尝试 2 轮
- 事件驱动 V4.2 推荐预算（`--max-rounds 2`，全量实测）：**仍 14/18**、
  **26 次 LLM 调用**、**27,559 token**、最大 prompt 1,310、8 次唤醒；
  去掉的第 3 次重规划只花在 4 个原失败题上，未损失任何通过题
- 事件驱动 V5（新增 `upload_cover` 技能，`--max-rounds 2`，全量实测）：
  **15/18（83.3%）**、25 次 LLM 调用、26,716 token、最大 prompt 1,341、
  7 次唤醒、端到端 597.7 s；T13 新通过，未丢失旧通过题；仍失败 T06/T10/T11
- 原生 Windows 桌面槽 `XHS-Desktop-Smoke`：D01/D02 **2/2**（pywinauto UIA，
  WinForms 窗口，3.1s、7 次 UIA 操作）；脚本化 smoke，不是 LLM 成绩
- V6 尝试（再加 3 个组合技能）全量 11/18、丢 5 道旧通过题，已撤回并恢复 V5；
  负结果归档 `benchmark/results/event_driven_pilots/...205505...`
- V7 尝试（补 `resume_first_draft` 注释 + publish 幂等）单题 T10 通过，
  全量 13/18（丢 T09/T14/T15），已撤回并恢复 V5；归档 `...210502...`
- 高层技能层 `XhsSkills`：18 条确定性技能级计划 18/18，36 次技能调用；
  底层 76 动作/108 快照/12.6s（脚本化验证，不是 AI 成绩）
- Harness CUA 纯截图试点：T01/T04 2/2，4 动作、约 8.6 秒（不含加载）
- v0.1 评测报告（`docs/04-evaluation-report.md`）
- 49 秒 Demo 草稿 + **62 秒带中文旁白 Demo** `benchmark/artifacts/demo_v04_narrated.mp4`
  （原草稿 + v0.4 真实结果段；见 docs/18）+ 重录/旁白脚本
- 本地 git 仓库、MIT LICENSE、多次提交（最新见 `git log -1`）
- 全量回归（2026-12-25）：smoke / golden paths / structured driver / visual fallback / MCP / skill layer / snapshot ref hygiene 全部 PASS
- **报名已提交**：用户 2026-12-25 18:26 左右报告在 Chrome 魔搭表单报名成功（成功截图待归档）

## 关键数字（防止口径混淆）

| 结果 | 含义 |
|---|---|
| 18/18 | 脚本化 golden controller：可解性验证，**不是 AI 模型** |
| 17/18 | 同一 golden 禁用 Canvas OCR，仅 T08 失败 |
| 6/18 | Qwen2.5-1.5B-Instruct 零样本真实 planner，CPU，float32 |
| 2/2 | Harness CUA 截图试点（T01、T04），只有 2 题，不是全量 |
| 18/18 · 36 技能调用 | skill plan：语义技能层的脚本化验证，不是 AI 成绩 |
| **13/18 · 29 次 LLM 调用** | 事件驱动技能规划 V2：真实 1.5B，两次复跑一致；组合改动，待消融/留出 |
| **14/18 · 30 次 LLM 调用** | 事件驱动 V4.1：V4 新观察事件 + 引擎修复；通过集同 V4，组合改动，待重复/消融 |
| **14/18 · 26 次 LLM 调用** | 事件驱动 V4.2：同 V4.1，`--max-rounds 2` 推荐预算；通过集一致，更省 token |
| **15/18 · 25 次 LLM 调用** | 事件驱动 V5：`upload_cover` 技能让 T13 通过；两次复跑逐题一致，组合改动，待消融/held-out |
| Desktop 2/2 | D01/D02 原生 WinForms/UIA smoke（脚本化；独立于 18 题 Web 榜） |

## 还没完成 / 待推进

1. **GitHub 远程仓库 + 魔搭项目页**：用户已登录 GitHub；还需要建空仓库/
   给仓库 URL，才能 push 和互链。
2. **全量真实 Harness Computer Use 基线**：目前只有 2 题截图试点；
   需要用户在实际 Harness Computer Use 环境跑 18 题并记录 token。
3. **原生桌面 / UIA**：已新增 2 题 WinForms/UIA smoke（D01/D02 2/2，脚本化）；
   仍缺原生文件对话框/跨应用任务、macOS AX 和桌面 LLM baseline。
4. **24K 小模型 planner 提升**：零样本 ref-level 1.5B 只有 6/18；3B、20 步、
   state feedback 无改善（见 `docs/09-planner-experiments.md`）。事件驱动
   技能规划 V2 13/18（两次一致）→ V4 14/18 → V4.1 修复后仍 14/18
   （`docs/13-event-driven-v4.md`），
   下一步：失败 schema 约束、完整 Watcher、消融与 held-out。
5. **完整 3 分钟旁白 Demo**：已有 62s 带旁白版（v0.4）；3 分钟完整版仍缺。
6. **正式评测报告最终版**：还缺全量 Harness 基线与消融补全。

## 现有提交

全部提交见 `git log --oneline`；已打标签 `v0.1.0`。

## 下一步（由用户决定）

1. 用户提供 GitHub 仓库 URL → push 远程、互链
2. 用户用真实 Harness 按 `benchmark/run_llm_baseline.py` 的指标口径跑 18 题基线
   （或授权我继续用 CUA 跑）
3. 提升 planner：事件驱动 V5 15/18 → 目标 17/18（需重复、消融与 held-out）
