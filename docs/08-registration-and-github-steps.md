# 报名与 GitHub 上线步骤

## 0. 关键区分

- **比赛报名**：魔搭事件页 https://modelscope.cn/events/455/signup
- **GitHub**：只用于开源仓库；不会自动完成比赛报名
- 截止：**2027-01-10 18:00（北京时间）**

## 1. 你本人登录魔搭并打开报名表

1. 打开 https://modelscope.cn/events/455/signup
2. 用手机号/已有魔搭账号登录（若页面提供其他登录方式也可以）
3. 若页面显示“报名暂未开放”，不要用 404 的课题静态页；用上面的报名入口。
   赛事主页显示报名期 2026-12-11 00:00—2027-01-10 18:00。

## 2. 报名表怎么填

| 字段 | 填写内容 |
|---|---|
| 主选课题 | **5.2 高速高精度桌面与浏览器混合执行引擎（Computer / Browser Use）** |
| 备选课题 | **5.1 低并发模型下的事件驱动 Personal Agent 框架与高频信号处理** |
| 姓名 / 手机号 / 微信号 | 你本人的信息（不用发给我） |
| 所在学校/公司 | 按实际：独立开发者，或 `肇庆理工学院（已毕业）` 一类实际填写 |
| Title | `独立开发者 / 技术负责人` |
| 魔搭个人主页链接 | 登录 modelscope.cn 后补全主页：教育/职业、Harness 自媒体提效实践、XHS-UseBench 项目、GitHub 链接；复制主页 URL |
| 为什么选 + 初步提案 | 粘贴 `docs/01-proposal-v1.md` 的「可直接粘贴的报名文本」整段 |
| 是否需要组队 | 选否/一人参赛（已有运营队友；若主办方后续有组队页，再邀请队友，不超 3 人） |
| 信息来源 | 选一个真实的即可 |

如需要更短版本，同一文件里有「如果需要更短的版本」。

提醒：
- 不要在提案里写“18/18 是 AI 成绩”；文件里已标注这是脚本化 golden 可解性验证。
- 报名成功后截图保存成功页。

## 3. GitHub：把本地 v0.1.0 推上去

本地仓库：`E:\harness\super-QMT\aiht2027-5.2`，已有标签 `v0.1.0`，提交 `77e15e9`。
里面已有 README、LICENSE、benchmark、engine、docs、Demo。

做法：
1. 打开 https://github.com/new
2. 仓库名建议 `xhs-usebench`；选 Public；**不要**勾选 Add README/.gitignore/License（避免和本地 commit 冲突）
3. 创建后把仓库 URL 发给我，例如 `https://github.com/<你>/xhs-usebench`
4. 我在本地执行 `git remote add origin <URL>` 并 push；
   - 若本机没有 GitHub 凭证，https push 可能失败
   - 替代：你在 GitHub 网页上传 ZIP，或给我一个只对这一个仓库有 Contents: write 权限的 fine-grained token（别发密码）

## 4. 报名后下一步

- 用真实 Harness Computer Use 跑 18 题全量基线（记录轮次/耗时/token/接管）
- 小模型 planner 目前 zero-shot 6/18，后续可做 few-shot/微调
- 补原生 OS 文件对话框/桌面 UIA 任务
- 录带旁白的完整版 Demo
