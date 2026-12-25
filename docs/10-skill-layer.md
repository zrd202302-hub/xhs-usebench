# 高层技能层（Skill Layer）：让 planner 选意图，而不是猜 ref

## 动机

1.5B 零样本 planner 的失败很像“知道目标，但不会把目标拆成控件动作”：
把按钮当输入框、忘了提交、在多个标签按钮间循环。给 prompt 加更多状态
（state feedback）实测无效（0/5），因此换一个方向：把「找控件 / 提交 /
等待 / 验证」下沉为代码，给 planner 一个语义化的技能菜单与参数。

## 实现

`engine/skills.py` 的 `XhsSkills`：

- 每次调用都重新抓紧凑快照；
- 按 role + 可见名称定位控件，不缓存旧的 eN ref；
- 返回动作后的快照，累计 `skill_calls`、`trace`、`vision_reads`；
- 动作仍全部走 `StructuredDriver` 的 click/fill/select/upload，记录不变。

主要技能：

| 技能 | 作用 |
|---|---|
| `open_section(搜索 / 写笔记 / 我的笔记)` | 通过可见导航进入页面 |
| `dismiss_popup()` | 如果出现「知道了」提示则关闭 |
| `search(keyword, kind, expand)` | 选类型、填关键词、点搜索、可选展开 |
| `add_top_results_to_shortlist(count)` | 把当前前 N 个结果加入调研清单 |
| `add_top_account_in_new_tab_to_shortlist(index)` | 新标签页打开主页、加入调研、关闭 |
| `read_visual_topic()` | 只读 Canvas 局部截图 + OCR，返回最高增长话题 |
| `compose(title, body, tags, cover)` | 写笔记、标题正文、建议标签、封面上传 |
| `save_draft()` | 保存草稿（绝不发布） |
| `publish()` | 发布 → 点确认发布 → 等我的笔记路由 |
| `resume_first_draft()` | 打开我的笔记 → 继续编辑 |
| `fill_field(name, text)` / `click_button(name)` | 单字段/按钮，用于校验错误恢复等路径 |
| `human_takeover()` / `refresh_qr()` | 扫码/验证码的人工接管点 |

18 条“技能级计划”在 `benchmark/skill_plans.py`，runner 为
`benchmark/run_skill_plans.py`。它们是**确定性脚本**，不是 AI 成绩。

## 结果（2026-12-25）

| 口径 | golden（底层 ref 控制流） | skill plan（语义技能控制流） |
|---|---:|---:|
| 通过 | 18/18 | **18/18** |
| 上层调用/动作数 | 68 个 primitive action | **36 次技能调用**（含 search 自动展开的 2 次子调用） |
| 每动作后快照 | 90 | 108 |
| 总时长（含起始导航） | 9.7 s | 12.6 s |
| 视觉读图 | 1 | 1 |

证据：`benchmark/results/skill_plans_20261225_185419_summary.md`。

### 读法

- 技能层把「上层要做几次决策」从 68 次底层动作压到 36 次语义调用
  （每题平均 2.0 次）。例如 T04 搜索只需 `search('AI工具', kind='notes')`，
  T09 只需 `compose(...) → save_draft()`，T08 只需
  `read_visual_topic() → compose(tags=[topic]) → publish()`。
- **底层动作没有变少**：76 次 primitive action、108 次快照，都比 golden
  多；因为它不用直接重置 URL，改为通过界面导航并进行更多自检。总耗时
  12.6 s，也比 golden 的 9.7 s 略慢。
- 所以它的价值是减少 planner 需要选择的动作/载荷和把关键写操作验证
  标准化，**不是性能加速**，更不是模型通过率提升。
- 技能层全路径有自动测试：`engine/tests/test_skill_layer.py`（18/18）。

## 边界

- 技能是 XHS-UseBench 沙盒领域动作；跨网站/桌面迁移还需要通用化
  （例如把定位器与技能参数化，或映射到真实页面的语义结构）。
- 仍是脚本化上层计划，没有证明 LLM 会选对技能。下一步必须做
  skill-level LLM planner，用短技能菜单和参数，在相同 18 题上对照 6/18。
- 技能里的 `human_takeover` 是执行**已由人工确认的接管点**，不代表
  自动破解二维码或验证码。
