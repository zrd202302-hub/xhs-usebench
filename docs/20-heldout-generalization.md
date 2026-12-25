# Held-out 泛化检查 v0.1（2026-12-25 晚）

## 为什么要做

主 18 题的 prompt 是根据失败轨迹迭代出来的，两次完整复跑逐题一致只能说明
**greedy 重放稳定**，不能排除 prompt 过拟合。因此新增 7 道从未参与 prompt
调优的 held-out 任务，直接沿用 V5 的模型、prompt 和预算（`max_rounds=2`），
看它是否能把已有能力迁移到新任务上。

held-out 只使用现有沙盒和技能层，不改 `app.js`、不改模型、不改 prompt。
先用确定性技能计划验证“题可解、判定器正确”，再跑模型。**这 7 题的结果
只用于衡量泛化；不要用失败轨迹回改同一版 prompt，否则它们就不再是 held-out。**

## 任务集

| 任务 | 考察点 | V5 结果 |
|---|---|---:|
| H01 搜索「效率」用户并加入粉丝最高者 | accounts 搜索 + shortlist | FAIL |
| H02 读 Canvas 热词图并保存话题草稿 | 视觉新观察 + 草稿（不是发布） | PASS |
| H03 编辑已有草稿并保存 | 先 `resume_first_draft`，改正文 | FAIL |
| H04 带封面和两个标签发布笔记 | compose + tags + cover + publish 组合 | PASS |
| H05 空标题校验后修正并发布 | 先触发校验、再修正发布 | FAIL |
| H06 展开用户结果并把粉丝前 2 名加入调研清单 | accounts 搜索 + expand + reasoning | FAIL |
| H07 搜索「DeepSeek」笔记 | 普通搜索 | PASS |

## 结果

| 配置 | 通过 | LLM calls | 总 token | 最大 prompt | 逐题耗时之和 | 说明 |
|---|---:|---:|---:|---:|---:|---|
| 确定性技能计划（可解性检查，不是 AI） | **7/7** | 0 | 0 | — | 6.25 s | 18 次技能调用、1 次视觉读图 |
| Qwen2.5-1.5B-Instruct，V5 配置 | **3/7（42.9%）** | 14 | 15,747 | 1,312 | 179.6 s | 7 次唤醒、2 次视觉读图 |
| 对照：同一配置在主 18 题 | 15/18（83.3%） | 25 | 26,716 | 1,341 | 597.7 s | 主集 prompt 已按失败迭代过 |

两个题目集的任务构成不同、held-out 只有 7 题，且只跑了单次 greedy；
因此不能把 42.9% 和 83.3% 当作严格同分布的差。但方向很明确：
**主集 83% 不能外推为“已经达到 90% 的泛化能力”。**

证据：
- `benchmark/results/heldout_golden_20261225_215545_summary.md`
- `benchmark/results/heldout_event_driven_baseline_20261225_215556_summary.md`

## 失败与现象

1. **技能名/参数误选，错误反馈没有纠正模型。**
   - H01 第一轮编造 `add_top_accounts_to_shortlist`；第二轮又把用户搜索设成
     `kind=notes`，随后没有「加入调研」按钮可点。
   - H06 第一轮发出 `search(type=users)`（缺 `keyword`）；第二轮同样落到
     `kind=notes`。这与主集 T06 的失败模式一致。
   - 说明“用户/账号 → `kind=accounts`”和技能名称约束对 1.5B 仍不稳定。

2. **已有草稿 → 新建草稿。**
   - H03 没有用 `resume_first_draft`，而是 `compose` 新建同名草稿并保存；
     结果出现重复草稿，终态校验失败。
   - 当前状态摘要虽然会显示草稿，但“编辑已有草稿”这一前置动作还没有
     强约束。

3. **空标题校验路径对模型不可达。**
   - H05 想执行 `compose(title="", ...)`，但 `execute_skill` 在
     页面校验发生之前就以“compose 缺少 title”拒绝；模型两轮重复同一计划。
   - 技能层的确定性计划能用 `fill_field("正文")` → `click_button("发布")` →
     `fill_field("标题")` → `publish` 通过，说明是**模型选技能/参数的空间**
     问题，不是题目或判定器问题。

4. **通过也不是“一次计划无错完成”。**
   - 3 个通过都经历了无效技能、无效参数或错误后重规划；H02 的首轮计划
     含未定义技能，H04 的首轮含无效的 shortlist 调用，H07 首轮把
     `expand=true` 加在了一个没有「展开更多」按钮的笔记结果页上（搜索本身
     已经生效，最终状态通过）。
   - 这提示异常重规划有价值，但当前 1.5B 的 zero-shot 计划能力仍是主瓶颈。
   - H07 的 `stop_reason` 仍是 `max_plan_rounds` 但 `passed=true`：最终分数
     以独立 evaluator 的终态为准，过程停止原因不能当成绩。

## 下一步（先不要污染 held-out）

1. 把这 7 题冻结为 held-out v0.1；若要调 prompt/技能，请另建 dev 子集，
   调整后同时重跑主 18 题和本 held-out，并分别报告。
2. 优先做通用修复：规范化/拒绝编造技能名并给出可执行的纠错提示；
   对“用户/账号”任务的 kind 约束更硬；把“已有草稿→继续编辑”前置状态
   显式化；为“先触发空标题校验再修正”导出可用技能路径。
3. 当前总任务数：18 主集 Web + 7 held-out Web + 2 桌面 = 27。
   主集成绩仍是 **15/18**，不要把 held-out 的通过数混入主集口径。

## 复现

```powershell
python benchmark/run_heldout_golden.py
python benchmark/run_event_driven_baseline.py --tasks-file benchmark/heldout_tasks.json --max-rounds 2 --out-prefix benchmark/results/heldout_event_driven_baseline
```
