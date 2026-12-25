# 事件驱动 V4：把“新观察”也当作事件，T08 通过，真实 1.5B 到 14/18

日期：2026-12-25 19:57（V4）/ 20:10（V4.1 引擎修复后复跑，UTC+8）  
结果：`benchmark/results/event_driven_baseline_20261225_195707_summary.md`（V4）；
`benchmark/results/event_driven_baseline_20261225_201038_summary.md`（V4.1 当前代码）

## 改了什么

V2 中，T08 执行 `read_visual_topic` 成功后已经拿到了
`top_topic=AI自动化`，但执行器仍继续执行旧的后续计划（`fill_field` 等无效
步骤），直到报错才重规划；三次尝试都没能变成正确的 compose→publish。

这正好对应“出现新信息时应该停下来重新想”的观察。V4 做了一处很小的
事件驱动改动：

- `read_visual_topic` 第一次成功返回 `top_topic` 时，**立即停止执行当前
  计划余下的步骤**，发出 `new_observation_top_topic` 事件；
- 下一轮规划 prompt 明确写入“新观察：read_visual_topic 返回 top_topic=…”；
- 后续 `compose` 的 `tags` 可以写 `{{top_topic}}`，执行器会替换；
- 仍然不给 evaluator 判据；仍然最多 3 次 planner 调用、max_new_tokens=320。

## 结果

| 指标 | 旧 ref-level | V2（两次一致） | **V4（本次）** |
|---|---:|---:|---:|
| 通过 | 6/18 | 13/18 | **14/18（77.8%）** |
| LLM 调用 | 162 | 29 | **28** |
| 总 token | 184,202 | 32,193 | **30,602** |
| 最大 prompt | 1,493 | 1,482 | 1,482 |
| 生成耗时 | 1,174.2 s | 509.5 s | **435.2 s** |
| 端到端（逐题和） | 1,256.1 s | 603.6 s | **534.1 s** |
| 唤醒 | — | 11 | 10 |

相对旧 ref-level baseline：调用 −82.7%，token −83.4%，生成耗时 −62.9%，
端到端 −57.5%，通过 +8 题。

V4 与 V2 的逐题比较已核对：**除 T08 外，其余 17 题的通过 / 调用数 / token
全部一致**。T08 从“3 次调用、3,843 token、FAIL”变为
“2 次调用、2,252 token、PASS”。V4 唯一触发的新事件是
`new_observation_top_topic`。

V4 通过集合：T01、T02、T03、T04、T05、T07、T08、T09、T12、T14、T15、T16、
T17、T18。仍失败 4 题：**T06、T10、T11、T13**。

## V4.1：两个引擎正确性修复后的复跑（当前代码）

复跑 T11 时发现两个与 planner 无关的引擎问题，已修复并全量复跑：

1. **旧 `data-agent-ref` 清理**（`engine/snapshot.py`）：动态重渲染后旧 DOM
   节点可能保留上一次的 ref，导致同一 `[data-agent-ref="e10"]` 匹配 2 个
   节点，Playwright strict mode 崩溃。现在每次 snapshot 前移除所有旧 ref
   再赋新 ref。回归测试：`engine/tests/test_snapshot_ref_hygiene.py`。
2. **premature_done 重规划**（`benchmark/run_event_driven_baseline.py`）：
   之前模型输出 `done` 但 evaluator 未过时直接停止，与设计文档“提前 done
   且判据未过应重规划”不一致。现在把它当事件，追加“你标记了 done 但任务
   还没通过，请检查遗漏”的历史后再规划。

V4.1 全量结果（20:10，`..._201038_summary.md`）：**仍 14/18**，通过题集
与 V4 完全一致；30 次 LLM 调用、33,042 token、最大 prompt 1,482、12 次唤醒。
与 V4 比较，唯一变化是 T11 从 1 次/1,038 token 变成 3 次/3,478 token（仍失败），
其余 17 题逐题一致。此次生成 700.0 s、端到端 817.3 s，明显高于上一次
435.2/534.1 s；机器负载波动很大，**不能用这两次耗时比较性能**。

## 口径

- V4 是真实 Qwen2.5-1.5B-Instruct 零样本，不是脚本化 golden；
- V4 与 V4.1（引擎修复后）全量都跑到 14/18，通过题集一致；V2 的两次也
  一致。V4/V4.1 各自只运行一次，仍建议再做独立重复；
- 这是**组合改动下的增量事件**，不是单变量消融；prompt 也按同一 18 题
  迭代过，仍有 held-out / 过拟合风险；
- `new_observation_top_topic` 是通用的“新信息事件”的一个特例，只接在
  `read_visual_topic` 上；还不是完整 Watcher（DOM 变化、弹窗等未监听）；
- 14/18 = 77.8%，离 18 题 90% 线（17/18）还差 3 题。

## 下一步

- 剩余 T06（用户搜索误用 notes）、T10（不先 resume 草稿）、
  T11（跳过空标题校验）、T13（封面字段不会用）要另找结构性约束；
- 对 V4 完整重复，并做「关闭新信息事件」的消融，验证这一条事件本身的贡献；
- 通用化 Watcher：DOM mutation、dialog、验证码/新标签页、预期缺失。
