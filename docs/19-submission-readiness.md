# 5.2 最终提交就绪清单（2026-12-25 21:26 快照）

## 结论

**本地技术材料已到可评审状态（v0.5），但还不能正式提交**：缺 GitHub 仓库
URL/推送权限、魔搭项目页发布；全量真实 Harness 18 题基线也未拿到。

## 官方要求逐项对照

| 要求 | 当前状态 | 证据 / 备注 |
|---|---|---|
| 2027-01-10 18:00 前报名 | 用户 12-25 报告已提交 | 成功页截图待归档 |
| 15–30 个可复现 Web+Desktop 任务 | **27 个：18 主集 Web + 7 held-out Web + 2 Desktop** | `benchmark/tasks.json` + `heldout_tasks.json` + `desktop_tasks.json`；held-out 与主集分开计分；桌面 2/2 是脚本 smoke，**尚无 LLM baseline**，也缺原生文件对话框 |
| 结构化 DOM/A11y 为主，Canvas 稀疏视觉兜底 | 完成 | snapshot/driver/vision；禁用 OCR 时 17/18，仅 T08 失败；T08 仅截 1 张 Canvas |
| 24K 上下文小模型稳定运行 | 已测 1.5B | 实际最大 prompt 1,341 token；32K 模型上下文 |
| 通过率 ≥90%，或较基线显著可复现提升 | **主集 15/18（83.3%），未到 90%；held-out 3/7（42.9%）** | 旧基线 6/18 → V5 15/18；两次完整复跑逐题一致、token −85.5%。但 held-out 暴露泛化差距，详见 `docs/20-heldout-generalization.md`；最终是否认可由评审决定 |
| 关键写操作真实成功校验 | 完成 | evaluator 读状态：drafts / lastPublishedId / tags / cover / events；点发布不等于通过 |
| 扫码、验证码交还人工 | 完成 | T01/T02/T15，humanEvents 记录 qr_login/captcha |
| 开源 GitHub + 魔搭；代码/测试/报告/复现脚本/演示 | **本地材料已全，远程发布未完成** | 最新 v0.5 zip；GitHub CLI 未登录、无 repo URL；魔搭项目页未发 |
| 评测报告 | 有，持续更新至 V5 | `docs/04-evaluation-report.md`；完整实验链 `docs/12`–`15` |
| 复现脚本 / 测试 | 有 | 6 套回归全绿；`snapshot_ref_hygiene` 新增通过；desktop smoke 2/2 |
| Demo 视频 | **62 秒带旁白 Demo** | `benchmark/artifacts/demo_v04_narrated.mp4`；仍不是 3 分钟完整版，TTS 非真人 |

最终回归（21:26，当前代码）：8/8 组通过 —— smoke、golden paths 18/18、
structured driver、visual fallback、MCP、skill layer 18/18、
snapshot ref hygiene、desktop smoke 2/2。

## 关键数字（不要混口径）

- **真实模型最佳**：Qwen2.5-1.5B-Instruct、CPU float32、greedy、无微调，
  V5 **15/18**、25 次 LLM 调用、26,716 token、最大 prompt 1,341、7 次唤醒；
  **两次完整复跑逐题一致**（`..._203934`, `..._211259`）。
- 旧 ref-level baseline：6/18、162 轮、184,202 token。提升 +9 题 / 2.5×，
  token −85.5%，调用 −84.6%。
- 脚本化：golden 18/18（9.7s，68 动作，90 快照，1 视觉）；skill plan 18/18；
  无视觉 17/18；CUA 截图试点 T01/T04 2/2（不是全量）。
- Desktop smoke：D01/D02 2/2，3.1s，7 次 UIA 操作，**脚本化，不计入 15/18**。

## 提交前必须解决 / 还需要用户

1. **GitHub**：建空 public 仓库（例如 `xhs-usebench`，不要勾 README/License），
   把 URL 发来；或授权用浏览器；当前 `gh auth status` 未登录，环境变量无 token。
2. **魔搭项目页**：需要用户账号或授权；GitHub 链接、模型/数据/报告互链。
3. **报名成功页截图**：补归档。
4. **真实 Harness Computer Use 18 题全量**：目前只有 T01/T04 2 题试点；
   需用户在实际环境跑或明确授权继续 CUA。
5. **提交前可选但建议**：V5 held-out、单变量消融、完整 DOM/弹窗 Watcher、
   原生文件对话框、3 分钟完整旁白 Demo、补齐失败 T06/T10/T11。

## 如果今天只做一件事

创建 GitHub 空仓库并把 URL 发来。我已准备好本地 git + tags
（`v0.1.0`、`v0.2.0-event-driven`、`v0.3.0`、`v0.3.0-v5-15of18`、
`v0.4.0-desktop`、`v0.5.0-narrated-demo`），一旦拿到 URL 即可
`git remote add origin … && git push -u origin main --tags`。

备用：上传本地 `dist/aiht2027-5.2-v0.5.0-narrated-demo.zip`（该目录被 gitignore；
5.76MB；SHA256 `3F1CA9DB611D3C64E9A5A5C9C20FAF066A1D4AE864A916276E2A93F873A78EC2`）。
