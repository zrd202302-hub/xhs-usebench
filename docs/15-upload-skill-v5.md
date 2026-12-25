# V5：补上 `upload_cover` 技能，T13 通过，真实 1.5B 到 15/18

日期：2026-12-25 20:39（UTC+8）  
结果：`benchmark/results/event_driven_baseline_20261225_203934_summary.md`

## 问题

V4.2 的 T13 失败轨迹：模型把「封面图」当按钮 `click_button`，还发明了
`browse_file` / `file_name` 等不存在的技能。它不会用 compose 的可选
`cover` 参数，也看不到一个“上传文件”的正式语义技能。

## 改动：把「上传文件」列为正式技能

- `engine/skills.py` 新增 `XhsSkills.upload_cover(path)`：在当前写笔记页
  找 role=`fileupload`、name=`封面图` 的控件并调用 driver.upload。
- `engine/skill_planner.py` 把 `{"skill":"upload_cover","path":"..."}` 加进
  PLAN 技能菜单，一行注释说“不要 click 封面图，没有 browse_file”；
  dispatch 同时接受 `upload_file` / `browse_file` 两个常见别名，路径经
  与 cover 相同的容错解析。
- **没有**改 PLAN 的规则段落、没有加长流程提示；只在技能清单里多一行。
  `max_rounds=2`，其他设置与 V4.2 相同，同一 18 题、同一 evaluator。

T13 单题：计划变成了
`compose(title, body) → upload_cover(path) → publish`，
1 次 LLM 调用、1,070 token、0 次唤醒即通过。

## V5 全量结果

| 指标 | V4.2（14/18） | **V5（本次）** |
|---|---:|---:|
| 通过 | 14/18 | **15/18（83.3%）** |
| LLM 调用 | 26 | **25** |
| 总 token | 27,559 | **26,716** |
| 最大 prompt | 1,310 | 1,341 |
| 唤醒 | 8 | 7 |
| 生成耗时 | 587.9 s | 495.2 s |
| 端到端（逐题和） | 694.8 s | 597.7 s |

相对旧 ref-level baseline：LLM 调用 −84.6%，token −85.5%，通过 6→15。

- 新增通过：**T13**；未丢失任何 V4.2 已通过题。
- 仍失败 3 题：**T06、T10、T11**。
- prompt 加了一行后，多数题 token 略增（约 +30）；
  T05 从 1 次变 2 次但通过，T18 从 2 次变 1 次，T13 从 2 次失败变 1 次通过。
- 通过题中 11 题只需 1 次初始规划，4 题需要 2 次；没有通过题需要超过 2 次。

### 复跑

21:12 的第二次完整 V5（`event_driven_baseline_20261225_211259_summary.md`）：
**同样 15/18、25 次 LLM 调用、26,716 token、最大 prompt 1,341、7 次唤醒**；
逐题通过、调用数、token 全部与首轮一致。耗时受主机负载波动：
生成 495.2→290.4 s、端到端 597.7→389.2 s，不作为性能差异。

## 口径

- 真实 Qwen2.5-1.5B-Instruct、CPU、float32、greedy、无微调；不是脚本化 golden。
- V5 两次完整复跑逐题一致；V2 两次一致、V4 与 V4.1 也到 14/18 可作为历史参照。
- 这是「V4.2 + 一个上传技能 + 一行技能菜单」的组合；仍非单变量消融。
- prompt 按同一 18 题迭代过，存在过拟合风险；没有 held-out，没有完整 Watcher。
- 15/18=83.3%，离 18 题 90% 线（17/18）还差 2 题。

## 下一步

- 剩余 T06（用户搜索误用 notes）、T10（不先 resume 草稿）、
  T11（跳过空标题校验）需要更硬的结构约束或新技能，而不是再堆 prompt。
- V5 已有两次一致复跑；补真正的 DOM/弹窗 Watcher；补原生桌面任务。

## 后续负结果：V6 组合技能扩展，已撤回

V5 之后试过再加三个语义组合技能（`search_users_and_shortlist`、
`publish_first_draft`、`submit_with_title_validation`），并在技能菜单
增加对应 3 行、调整了位置。单题小测中 T10 确实通过，但 T06/T11 没有
正确调用新技能；全 18 题（`--max-rounds 2`）反而只有 **11/18**
（26 次调用、30,139 token）：T10 新通过，却丢失 T07、T08、T14、T15、T18。

1.5B 面对更长技能菜单的选择稳定性明显下降。已**撤回 V6 的所有代码改动**
恢复 V5；负结果归档：
- `benchmark/results/event_driven_pilots/event_driven_baseline_20261225_205505_summary.md`
- 子集测试：`..._205049_summary.md`、`..._205326_summary.md`

结论：不能靠继续堆复合技能/提示来冲 18/18；后续如果扩展技能，必须先解决
选择稳定性（例如技能检索/两阶段先选技能再填参数）并做全量验证。

## 后续负结果：V7 草稿/发布修复，已撤回

随后只做两个看似安全的改动：

1. 给 PLAN 菜单的 `resume_first_draft` 补上缺失的功能注释。单题 T10 因而
   正确先 `resume_first_draft`；但模型接着计划
   `click_button 发布 → publish`，因为确认弹窗已打开，`publish` 再次找发布
   按钮而超时。
2. 让 `XhsSkills.publish()` 幂等：若「确认发布」弹窗已打开，直接点确认。
   T10 单题通过（1 次调用、1,021 token）。

但全 18 题（`--max-rounds 2`）只有 **13/18**（26 次调用、28,893 token）：
T10 新通过，却丢失 T09、T14、T15。小改动改变了 prompt，1.5B 的计划分布
随之变化。已回滚两处并恢复 V5；负结果归档
`benchmark/results/event_driven_pilots/event_driven_baseline_20261225_210502_summary.md`
（单题 `..._210329`、`..._210434`）。

教训：**不能根据单题改善就直接保留；任何 prompt/技能改动都必须用全 18 题
验证净收益。** 当前最佳仍是 V5 的 15/18。
