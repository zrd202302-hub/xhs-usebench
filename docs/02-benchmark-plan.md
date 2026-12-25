# 5.2 Baseline 任务草案（已被 benchmark/tasks.json 取代）

> 2026-12-25 更新：实际实现的 18 道任务、场景和自动判定器在
> [`benchmark/tasks.json`](../benchmark/tasks.json)、
> [`benchmark/evaluators.py`](../benchmark/evaluators.py)。
> 本文保留为最初的 10 题想法记录，不再作为任务来源。

> 目标：先证明现有 Harness Computer Use 流程可以「被度量」。正式比赛要扩到 15–30 个任务，并加本地沙盒/合规公开场景，保证评审可复现。
> 真实小红书流程只做补充演示；不要公开账号 Cookie/个人信息。

## 先测的 10 个任务

| ID | 类别 | 任务 | 成功判据 | 人工接管点 |
|---|---|---|---|---|
| T01 | 启动/浏览器 | 启动浏览器，打开小红书创作服务平台 | 正确页面已加载；记录耗时/轮次 | 无 |
| T02 | 登录接管 | 进入登录页，提示人工扫码，人工确认后继续 | 检测到已登录；未登录不盲目重试 | 扫码登录 |
| T03 | 搜索 | 搜索关键词「AI工具」，返回结果页 | 关键词正确填入，结果列表出现 | 验证码/登录失效 |
| T04 | 对标账号 | 按规则找出 5 个对标账号并记录昵称、主页链接、粉丝数 | 5 条记录齐全，链接可打开，重复率 0 | 登录遮挡/弹窗 |
| T05 | 对标笔记 | 打开 3 个候选账号，抓取最近 3 篇笔记的标题和点赞数 | 字段正确、顺序正确、无重复 | 弹窗/新标签 |
| T06 | 写笔记 | 新建笔记，填入标题、正文、3 个话题 | 标题/正文无截断；话题都成为话题标签 | 编辑器异常 |
| T07 | 本地图片 | 从本地文件夹选择封面图并上传 | 图片出现在预览，顺序正确 | 文件选择器（桌面） |
| T08 | 发布 | 提交发布，并验证是否真的发布成功 | 能在作品管理里找到对应笔记；无假成功 | 发布确认/验证码 |
| T09 | 异常恢复 | 在数据未保存时出现弹窗/断网，重试后仍不重复发布 | 恢复后状态正确；无重复作品 | 异常处理/人工确认 |
| T10 | 跨端混合 | 用桌面文件管理器读取本地 `note.txt`，将正文填入编辑器 | 文本与本地一致，无编码/换行错误 | 无 |

## 一局记录字段（每个任务跑 3 次）

```
task_id, run_id, start_time, end_time, success(bool), llm_rounds,
step_count, token_estimate, human_takeover_count, takeover_reason,
failure_type, failure_detail, retry_count, false_success(bool),
model, screenshot_path, notes
```

## 失败类型初版

- `LOGIN_REQUIRED` / `CAPTCHA` / `QR_EXPIRED`
- `SELECTOR_NOT_FOUND` / `CANVAS_OR_CUSTOM_UI`
- `POPUP_BLOCKED` / `NAVIGATION_TIMEOUT`
- `EDITOR_INPUT_FAILED` / `FILE_DIALOG_FAILED`
- `WRITE_NOT_VERIFIED` / `FALSE_SUCCESS`
- `DUPLICATE_ACTION` / `RATE_LIMITED`
- `HUMAN_TAKEOVER_TIMEOUT`

## 基线要回答的问题

1. 当前一条完整流程要多少轮 LLM 调用、多少秒、多少 Token？
2. 哪些步骤容易失败/重试？扫码登录之外还有人要介入吗？
3. 哪些任务在纯视觉/纯结构化下会失败？
4. 哪些写操作会出现「看起来点了发布，其实没发出来」？

## 之后扩到 15–30 个任务的方向

- 不同笔记类型：空标题、超长文、多图、含 emoji、话题联想、草稿保存/恢复
- 对标搜索：不同关键词、筛选条件、排序、翻页
- 异常：网络慢、重复点击、页面刷新后状态丢失、二次确认
- 桌面混合：本地截图、文件选择器、多窗口切换、剪贴板
- 合规：所有公开评测任务使用沙盒/合成页面；真实流程仅补充展示
