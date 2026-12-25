# 3 分钟 Demo 视频分镜（草稿）

> 2026-12-25 已录出一版 **49 秒 Demo 草稿**（无旁白、烧录字幕），
> 位于 `benchmark/artifacts/demo_draft.mp4`；重录脚本 `scripts/record_demo.py`。
> 同日晚又生成 **62 秒带中文旁白 Demo** `benchmark/artifacts/demo_v04_narrated.mp4`
> （原草稿 + v0.4 真实结果段），见 `docs/18-narrated-demo-v04.md`；3 分钟完整版仍未录。
> 覆盖：开场 → 结构化优先概念 → T08 Canvas 稀疏 OCR → T01/T15 人工接管 →
> 18/18 vs 17/18 消融结果 → MCP 14 工具。完整 3 分钟旁白版待补。

目标：证明 5.2 的三件事——**结构化优先、稀疏视觉兜底、可复现评测**；
同时展示人工接管与发布校验。不是“AI 涨粉赛”叙事。

## 0:00–0:15 开场

- 画面：项目标题 `XHS-UseBench` / 18 题列表 overlays。
- 旁白：我们做的是 Computer / Browser Use 的混合执行引擎。场景是
  小红书内容运营，但评测不靠流量，靠可复现的任务。
- 字幕：`AIHT 2027 · 5.2 · Computer / Browser Use`

## 0:15–0:35 为什么不是纯视觉 / 纯 DOM

- 画面：一张分层图（结构化快照 → ref → 动作 → 状态验证；仅 Canvas 触发视觉）
- 口述：纯截图慢且贵，纯 DOM 在 Canvas、自绘控件、弹窗有盲区；
  所以结构化优先，视觉按需。
- 字幕：`结构化优先 + 稀疏视觉兜底 + 写操作校验 + 人工接管`

## 0:35–1:20 T08：Canvas 读图（视觉关键证据）

- 打开 `/?scenario=base#/dashboard`，展示「本周热词雷达」Canvas。
- 展示 snapshot：没有 top-topic 文本，`visual_fallback_suggested: true`。
- 运行 `test_visual_fallback.py`（或演示 `browser_read_visual`）。
- 屏幕上出现 OCR 行：`AI自动化 +42% / AI工具 +30% / AI编程 +18% / AI绘画 +12%`。
- 自动进入写笔记：标题「本周热词观察」，添加标签 `AI自动化`，发布确认，
  「我的笔记」出现新笔记，判分 `PASS T08`。
- 字幕：`仅 1 张 Canvas 局部截图 · OCR ≈ 2.3s`

## 1:20–1:45 结构化动作与检索/筛选

- 展示搜索「AI工具」→ 切用户 → 展开更多 → 加 Top3 到调研清单（T05/T06）。
- 展示新增快照节点表：`ref / role / name / value / bbox`。
- 旁白：每一步只给模型可见节点的紧凑快照，不需要整页 HTML；点击只传 ref。

## 1:45–2:10 人工接管与写操作校验

- T01：登录页二维码 → 「等待人工扫码确认」→ 登录后恢复工作台。
- T15：搜索触发安全验证 → 不绕过 → 人工验证后继续。
- T11：空标题触发校验 → 补上标题 → 发布后在我的笔记里确认，防止假成功。
- 字幕：`humanEvents: qr_login / captcha`、`lastPublishedId`

## 2:10–2:30 可复现评测

- 终端运行 `python benchmark/run_benchmark.py --controller golden`，
  出现 18/18 表格；或叠放 summary.md 截图。
- 再切到 `golden_no_vision`：17/18，仅 T08 FAIL。
- 字幕：`18 题 · 自动判定 · 18/18（脚本化可解性验证，不是 AI 基线）`
- 提到：`90 快照 / 68 动作 / 1 次视觉读图 / 9.7s`

## 2:30–2:50 MCP Server 与开源交付

- 展示 `engine/mcp_server.py` 14 个工具名 + 实际 client call 日志。
- 字幕：`browser_snapshot / click / fill / select / upload / read_visual / evaluate`
- 展示仓库文件和 `LICENSE`，GitHub + 魔搭互链（发布后补链接）。

## 2:50–3:00 收尾

- 旁白：下一步是用真实 Harness Computer Use 跑基线，并做结构化/视觉的
  消融对比；目标是在 24K 小模型下把轮次和 Token 降下来，同时保证写操作
  真实成功、异常可接管。
- 字幕：`XHS-UseBench · 可复现 · 双开源`

## 录制素材清单

- [ ] `benchmark/artifacts/smoke_dashboard.png`
- [ ] 运行 `test_visual_fallback.py` 的终端输出
- [ ] 运行 `run_benchmark.py --controller golden` 的终端输出
- [ ] 运行 `run_benchmark.py --controller golden_no_vision` 的终端输出
- [ ] MCP Client 测试输出
- [ ] 视频封面：项目名 + 18 题

## 录制原则

- 不要在 Demo 里把 golden controller 的 18/18 说成 AI 模型成绩；
  字幕明确标注「脚本化可解性验证」。
- 不要展示真实账号、Cookie 或真实平台后台；只用本地沙盒。
- 所有视频不超过 3 分钟，字幕比旁白更重要（可无声播放）。
