# Planner v2 实验记录（截至 2026-12-25）

> 后续更新（19:27）：技能级事件驱动原型 V2 已把同模型真实通过率提升到
> **14/18**（V4，28 次调用、30,602 token，单次；V2 13/18 两次完整复跑一致）。本文下面的 6/18 是旧的
> ref-level 步进式主基线，不再是最佳结果。见 `docs/12-event-driven-baseline.md`。
> 19:39 额外加固计划 prompt 的 V3 尝试在原失败 5 题上 0/5，已撤回。

目标：把真实小模型基线从 Qwen2.5-1.5B 零样本 **6/18** 往上提。
这一轮只做低成本、可回滚的对照，先不承诺通过率。
所有实验都用同一套 18 题和同一 evaluator，没有改题。

## 主基线（不变）

- 模型：Qwen2.5-1.5B-Instruct，CPU float32，无微调，greedy
- 每任务最多 12 步，每步最多 96 新 token
- 通过：**6/18**（T01、T02、T03、T04、T15、T18）
- 162 轮、184,202 token、最大 prompt 1,493 token
- 结果：`benchmark/results/llm_baseline_20261225_173031_summary.md`

## 负结果（没有提高通过率）

| 实验 | 题 | 结果 | 观察 |
|---|---|---:|---|
| Qwen2.5-3B-Instruct zero-shot | T09 | 0/1 | 12 步 178s；重复按 Enter/fill，仍没保存草稿 |
| 1.5B，max_steps 12→20 | T09 | 0/1 | 一直对标签建议按钮 fill→click，走到上传还在错，仍未保存；不是步数不够 |
| 1.5B，加长「快捷流程」prompt | T09 | 0/1 | 17,153 token，仍失败；长提示反而更差，已撤回 |
| 1.5B，state feedback prompt | T09 | 0/1 | 15,926 token（baseline 14,734），仍对标签按钮循环 fill |
| 1.5B，state feedback prompt | T05、T11、T14、T16 | 0/4 | 总 token 56,093；四题 prompt 都变长，没有新增通过 |

state feedback 的原始想法：每一步把成功判据 + 从 `window.__xhs.getState()`
提取的紧凑进度（标题/正文/标签、草稿箱、最近搜索、调研清单、弹窗状态等）
放进 prompt，理论上能让 1.5B 知道“还差什么”。实测它仍分不清 button 与
textbox、记不住旧 ref；更多文字没有变成更对的动作。

state feedback 的结果归档在 `benchmark/results/llm_pilots/`：

- `llm_baseline_20261225_184039_summary.md`（T09）
- `llm_baseline_20261225_184358_summary.md`（T05/T11/T14/T16）

提交前复现检查：保留开关后，用**不加** `--state-feedback` 的默认参数重跑
T04，得到与主基线完全一致的 PASS、3 步、2,789 token（结果文件
`llm_pilots/llm_baseline_20261225_185125_summary.md`）。默认 prompt
没有变化，6/18 结果仍可按原参数复现。

## 保留的代码接口

`benchmark/run_llm_baseline.py --state-feedback` 保留为**实验开关**，
默认关闭。默认 prompt 仍与 6/18 基线完全一致，便于从 git 重跑。
负结果信号：这条小模型路线里，继续堆 prompt 的收益很低。

## 下一步（优先级从高到低）

1. **把成功路径变成显式技能**：例如 `search_accounts(query, type)`、
   `add_tag(tag)`、`save_draft()`、`confirm_publish()`；planner 只选技能与
   填参数，不再逐按钮猜。
2. **确定性工作流 Golden 的工程化**：golden controller 已经 18/18，把它
   做成技能库/参考策略，并单独评测 LLM planner 的增量贡献。
3. **微调**：用 golden 轨迹生成短轨迹 SFT 数据（state→action），先小规模
   LoRA，再做 held-out 题验证；不要继续把整段流程塞进 prompt。
4. **真实 Harness 18 题基线 + token**：需要用户实际环境或 CUA 授权。

## 口径

以上都是内部 pilot，不是官方评测结果。18/18 是脚本化 golden 可解性，
6/18 是真实 1.5B 零样本模型。任何新 prompt 想写进主基线，必须先跑满
18 题并单独记录，不能拿 0/5 的 pilot 混进 6/18 的总表。
