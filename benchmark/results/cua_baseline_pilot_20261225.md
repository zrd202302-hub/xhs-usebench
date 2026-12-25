# Harness Computer Use 截图试点（2026-12-25）

这不是完整的 18 题基线，而是在当前 CUA 会话中做的 2 题纯截图试点，用于
验证用户现有的 Harness Computer Use 路线可以跑通 XHS-UseBench。

## 环境与方法

- Windows，CUA `getCapabilities`: accessibility=true, screenRecording=true,
  systemInput=false, sessionLocked=false
- 启动新的 Microsoft Edge 窗口（`cua.getApp('MSEdge')` → launch）
- CUA 的 accessibility tree 在地址栏导航后仍停留在旧页面（2345 导航），
  搜索“关键词”/“搜索对标”均不存在；因此按规范改用**截图 + 坐标 click**。
- 新标签页通过地址栏 `Ctrl+L` 输入 URL 打开本地沙盒
- 时间从第一个页面交互动作前开始，到核对成功截图为止；**不包含地址栏导航
  与页面加载时间**。
- 成功由截图肉眼确认（不是 `__xhs.getState()` 自动判定）；没有测量 token。

## 结果

| task | 动作 | 动作列表 | 耗时 | 截图确认 |
|---|---|---:|---|---|
| T01 签到二维码登录 | 1 | click「模拟人工扫码确认」 | 2.126 s | `cua_t01_dashboard.png`：进入内容运营工作台 |
| T04 搜索「AI工具」笔记 | 3 | click 关键词框 → typeText「AI工具」→ click「搜索」 | 6.427 s | `cua_t04_search_results.png`：搜索：AI工具 · 共 13 条 |

合计：**2/2 视觉确认成功，4 个动作，动作耗时约 8.6 秒**。

## 截图证据

- `benchmark/artifacts/cua_t01_login.png`（登录页）
- `benchmark/artifacts/cua_t01_dashboard.png`（登录成功）
- `benchmark/artifacts/cua_t04_search_results.png`（13 条结果）

## 局限

- 只有 T01、T04 两道简单题；不是 18 题全量结果。
- 没有自动 evaluator 判定（避免用另一套 headless 浏览器状态误判）；
  成功依据是截图。
- 没有 token 用量数据。
- 不能单凭这 2 题推断纯视觉路线的全量通过率；也不能与结构化引擎的
  18/18 直接相除比较（口径不同）。
- 这是一次手工控制流的试点，不是独立重复实验。
