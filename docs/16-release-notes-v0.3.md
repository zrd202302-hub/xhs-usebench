# v0.3.0 Release Notes（2026-12-25）

**快照标签**：`v0.3.0-v5-15of18`（代码与结果提交 `5afda1e`；之后仅做 README/发行说明整理）  
**定位**：AIHT 2027 课题 5.2「高速高精度桌面与浏览器混合执行引擎」的本地评测基准 + 混合执行引擎原型 + 真实小模型对比。

## 当前最佳成绩（真实模型）

Qwen2.5-1.5B-Instruct，CPU float32，greedy，无微调；`--max-rounds 2`：

| 指标 | 数值 |
|---|---:|
| 通过率 | **15/18（83.3%）** |
| LLM 调用 | **25** |
| 总 token | **26,716** |
| 最大 prompt | 1,341 |
| 唤醒次数 | 7 |
| 复现性 | 两次完整运行逐题通过/调用/token 完全一致 |

仍失败：T06（用户搜索/粉丝前3调研）、T10（打开已有草稿发布）、T11（空标题校验后发布）。

## 结果阶梯（口径分开）

| 口径 | 结果 |
|---|---:|
| 脚本化 golden controller（18 题可解性） | 18/18，9.7s，68 动作，90 快照，1 次视觉 |
| 金标准禁用 Canvas OCR | 17/18，仅 T08 失败（证明视觉兜底必要） |
| 脚本化技能级计划 skill plans | 18/18，36 次技能调用（不是 AI 成绩） |
| 旧：Qwen1.5B ref-level 逐步 planner | 6/18，162 轮，184,202 token |
| 事件驱动 V2（异常重规划） | 13/18，29 次调用，32,193 token（两次一致） |
| V4.2 预算裁剪 | 14/18，26 次调用，27,559 token |
| **V5（`upload_cover` 技能）** | **15/18，25 次调用，26,716 token（两次一致）** |
| Harness CUA 纯截图试点 | 2/2（T01/T04），仅试点、无 token 统计 |

## 包内入口

- `benchmark/`：18 题 `tasks.json`、本地沙盒、`evaluators.py`、运行与结果
- `engine/`：`snapshot.py`（DOM/A11y 快照）、`driver.py`（Playwright ref 动作）、
  `vision.py`（仅 Canvas 局部 OCR）、`mcp_server.py`（14 工具）、
  `skills.py`（XhsSkills）、`skill_planner.py`、`llm_planner.py`
- `docs/04-evaluation-report.md`：主评测报告（含 V5 与局限）
- `docs/11-event-driven-flow.md` + `docs/assets/flow-compare.png`：事件驱动 vs 步进式流程图
- `docs/12` ~ `docs/15`：V2 → V4 → V5 的实验与负结果
- `docs/07-progress-summary.md`：当前进度与缺口

## 验证命令

```powershell
python -m pip install -r engine/requirements.txt
python benchmark/tests/smoke_test.py
python benchmark/tests/golden_paths.py
python engine/tests/test_structured_driver.py
python engine/tests/test_visual_fallback.py
python engine/tests/test_mcp_server.py
python engine/tests/test_skill_layer.py
python engine/tests/test_snapshot_ref_hygiene.py
python benchmark/run_benchmark.py --controller golden
python benchmark/run_benchmark.py --controller golden_no_vision
python benchmark/run_skill_plans.py
python benchmark/run_llm_baseline.py --tasks T01,T02,T03,T04,T05,T06,T07,T08,T09,T10,T11,T12,T13,T14,T15,T16,T17,T18 --max-steps 12
python benchmark/run_event_driven_baseline.py --max-rounds 2
```

## 已知边界（必须随发布保留）

- 只有本地 Web 沙盒，无真实小红书账号/密码/Cookie；尚未覆盖 Windows UIA / macOS AX 原生桌面任务。
- 最佳 15/18 是组合改动（结构化快照 + XhsSkills + 一次规划/异常重规划 + 新观察事件 + upload_cover），
  不是纯事件驱动的单变量效果；prompt 按同一 18 题迭代过，没有 held-out。
- 事件是程序性（skill 失败、计划耗尽、premature_done、`read_visual_topic` 新观察），
  尚未实现 DOM MutationObserver / dialog 的完整 Watcher。
- 尚未拿到 GitHub 仓库 URL 与魔搭项目页发布权限；没有全量真实 Harness 18 题基线；
  Demo 仍只有 49 秒字幕草稿，无旁白。
