# 事件驱动技能规划原型 V2：真实 1.5B 从 6/18 到 13/18

> 后续：V4 增加了 `read_visual_topic` 的“新观察事件”后，T08 通过，
> **14/18、28 次调用、30,602 token**（单次）。见 `docs/13-event-driven-v4.md`；
> 本文保留 V2 作为可复跑基线和负结果记录。

日期：2026-12-25 首跑 19:27、复跑 19:44（UTC+8）  
结果：首跑 `benchmark/results/event_driven_baseline_20261225_192710_summary.md`；
复跑 `benchmark/results/event_driven_baseline_20261225_194449_summary.md`

## 一句话

把「每一步都问 1.5B 选一个按钮」改成「一次给出技能计划 → XhsSkills 连续执行
→ 只有技能失败或计划没完成才重新规划」，同一 18 题、同一 evaluator 下：

**通过率 6/18 → 13/18（33.3% → 72.2%）；LLM 调用 162 → 29；
token 184,202 → 32,193；总时长 1,256.1 s → 603.6 s。**

这是**真实 Qwen2.5-1.5B-Instruct 零样本**的运行，不是脚本化 golden。
同一配置完整跑了两次，逐题通过、调用数、token 完全一致；但它与旧 baseline
不是单变量对照，详见「有效性」。

## 方法

- 模型：Qwen2.5-1.5B-Instruct，CPU float32，无微调，greedy；
  32K 上下文，实际最大 prompt 1,482 token。
- 同一套 18 题、同一场景、同一自动 evaluator；题目未改。
- 系统 prompt 给一份**语义技能菜单**（search、compose、save_draft、publish、
  read_visual_topic…），**不给 DOM 节点表，也不给 evaluator 判据**。
- 每次 planner 调用看到：任务原文、结构化的当前状态摘要、页面文字节选
  （≤900 字符）、此前执行结果。
- 模型一次输出 `{"plan":[技能对象, ...]}`，最多 8 步；每任务最多 3 次
  planner 调用（首次计划 + 最多 2 次重规划）。
- 执行器 `XhsSkills` 连续执行技能，内部 click/fill/select/upload、快照和
  Canvas OCR 都不调用 LLM；每个技能后做 evaluator 判定。
- 只有 skill 抛错、计划耗尽/提前 done 且判据未过时，才带着执行记录与
  最新状态重新规划。通过即停止。
- `max_new_tokens=320`（旧 ref-level baseline 是 96）——因为一个技能调用
  包含多个参数，不能把这当成对等预算。

复现：

```powershell
python benchmark/run_event_driven_baseline.py --max-rounds 3
```

## 主结果对比

| 指标 | 旧：ref-level 步进式 | 新：事件驱动技能规划 V2 | 变化 |
|---|---:|---:|---:|
| 通过 | 6/18（33.3%） | **13/18（72.2%）** | +7 题 |
| LLM 轮次 | 162 | **29** | −82.1% |
| 总 token | 184,202 | **32,193** | −82.5% |
| 最大 prompt | 1,493 | 1,482 | 基本持平 |
| 生成耗时 | 1,174.2 s | **509.5 s** | −56.6% |
| 端到端（逐题和） | 1,256.1 s | **603.6 s** | −51.9% |

旧 6 题 **全部保留**；新增通过 7 题：T05、T07、T09、T12、T14、T16、T17。
仍失败 5 题：T06、T08、T10、T11、T13。

29 次 planner 调用里，18 次是每题 1 次初始规划，另外 11 次是唤醒后重规划。
10 个通过任务只需 1 次调用；T07、T15、T18 各 2 次后通过；4 个用满 3 次
仍失败的题是 T06、T08、T10、T13。T11 只用了 1 次就过早输出 done。

按调用数：11 题只用 1 次（10 过 1 挂），3 题用 2 次（全过），4 题用 3 次
（全挂）。说明「一次写计划 + 执行器接管」对能一次想清楚的题显著有效，
想不清的题会被多轮重规划放大成本。

### 复跑

19:44 第二次全量（`event_driven_baseline_20261225_194449_summary.md`）：
**也是 13/18、29 次 LLM 调用、32,193 token**；逐题通过题集、逐题调用数、
逐题 token 全部一致。只有耗时正常抖动：生成 509.5 s → 512.7 s，端到端
603.6 s → 605.3 s。两次都是 greedy 解码，所以两次结果完全同构；这证明
运行稳定可重复，但**不是独立随机样本的方差估计**。

## 失败归因（5 题）

- **T06 粉丝前3账号**：三次都把用户搜索写成 notes，随后
  `add_top_results_to_shortlist` 找不到「加入调研」并报错；它没有从错误
  改回 `kind="accounts"`，只是重复。
- **T08 Canvas 读图后选标签并发布**：`read_visual_topic` 成功，但后续计划
  混入 `fill_field`（还在首页没有编辑器）、`add_top_results_to_shortlist`、
  出现 `{{top_topic}}` 的复杂用法；未形成可执行 compose→publish。
- **T10 打开草稿并发布**：没先用 `resume_first_draft`，而是 compose 新建、
  保存、发布，再试图找草稿；状态被它自己改变后走偏。
- **T11 空标题校验**：直接 compose 带标题—发布，跳过了题目要求的“先空标题
  发布触发校验”。虽然它发布的 note 基本正确，evaluator 正确判失败。
- **T13 上传封面**：把「封面图」当按钮 `click_button`、还编了
  `browse_file` 技能，没用 `compose(..., cover="benchmark/fixtures/cover.png")`。

共同点：模型的**语义技能选择**比逐控件猜好了很多，但仍会编造不存在的
技能/参数、忘记 skill 的前置状态。下一步应约束 skill schema 与参数，
并给失败恢复正确的反馈；不是继续堆 prompt 模板。

## 迭代记录

1. 19:13：**skill-level 单步 planner**（每成功一个技能就问一次）在 T09 上
   失败：第一步 compose 正确，第二步起反复 `fill_field`。见
   `benchmark/results/skill_llm_pilots/`。这说明「每一步都问模型」正是
   问题的一部分。
2. 19:16：plan-once 原型在 T09 首次通过：1 次调用、882 token、0 wake。
3. 19:16 全 18 题：6/18，29 次调用、26,996 token；通过名单与旧 baseline
   不同，且 T01/T02/T03/T15 因 prompt 没写清技能功能而 parse error。
4. 补上 `human_takeover` 等技能注释、账户/笔记 kind 规则、把可选 cover 的
   占位符当无封面后：失败子集 7/8 通过。
5. 19:27 全 18 题 V2：13/18。
6. 19:39 V3 尝试：给计划 prompt 再加 4 条针对性契约（空标题校验流程、
   已有草稿先 resume、封面只用 cover、read_visual 后直接 compose），
   只在原失败 5 题上测，结果 **0/5，没有改善**；T10/T13 还开始连续
   attempt `confirm_publish`/`browse_file` 等无效动作，T11 重复不存在的
   `confirm_publish`。说明 1.5B 对更长、更细的规则注入不敏感，已撤回 V3，
   恢复 V2（结果见 `benchmark/results/event_driven_pilots/event_driven_baseline_20261225_193952_summary.md`）。

中间 V1 全量、V2 子集与 T09 pilot 归档在
`benchmark/results/event_driven_pilots/`；V2 为当前结果。

## 有效性（必须说明）

- **同一配置完整运行两次，结果逐题一致**（13/18、29 次调用、32,193 token）。
  但两次都是 greedy，等价于确定性重放；旧 baseline 仍只跑了一次，还不能
  给出统计方差。
- 这是**组合改动**：技能层 + 一次规划/异常重规划 + prompt 重写 +
  max_new_tokens 96→320。不能把 6→13 全部归因于「事件驱动」一个因素；
  要做消融：skill-level 步进式 18 题、plan-once 固定预算等。
- prompt 是根据同一 18 题的失败改的，存在 benchmark 过拟合风险；
  复跑一致不能消除这个风险；仍需要新 held-out 任务验证。
- 这里的「事件」目前是程序性的 **skill 后置失败 / 计划耗尽**，还没实现
  DOM MutationObserver、弹窗检测、截图 diff 的 Watcher；它不是完整事件驱动。
- 13/18 仍未达到官方 90% 线（18 题至少 17/18），但相对旧 6/18 显著提升，
  且两次完整运行逐题一致；结论仍须等单变量消融与 held-out。

## 下一步

1. 按失败归因修 skill schema 约束、未知技能的错误提示与恢复策略
   （尤其 T06、T10、T13）；提高一次计划成功率。
2. 已有两次完整复跑（逐题一致）；可补第 3 次。加 skill-level stepwise /
   plan-once 的对照，隔离「调度层」本身的贡献。
3. 真 Watcher：弹窗/URL/验证码/新标签/预期缺失的事件监听与最小上下文。
4. 最后再更新提案、报告、Demo 和开源仓库。
