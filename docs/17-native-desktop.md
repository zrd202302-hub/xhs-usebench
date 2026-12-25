# 原生 Windows 桌面槽：XHS-Desktop-Smoke（2 题）

日期：2026-12-25 21:22（UTC+8）  
结果：`benchmark/results/desktop_smoke_20261225_212229_summary.md`

## 为什么加

此前 18 题全部是本地 Web 沙盒；虽然 T13/T17 使用文件输入/读取，但没有真正的
Windows 原生窗口。这不能完全覆盖官方“Web + Desktop”。本轮新增一个
**独立的桌面 smoke 套件**（不混入原 18 题模型分数线）：

- `benchmark/desktop_tasks.json`：D01、D02
- `benchmark/desktop/XhsDesktopNotes.cs`：C# WinForms 原生窗口
- `scripts/build_desktop_app.py`：用 .NET Framework `csc.exe` 编译
- `engine/requirements-desktop.txt`：`pywinauto==0.6.9`
- `benchmark/desktop_evaluators.py`、`benchmark/run_desktop_bench.py`

## 应用和任务

原生 WinForms「XHS 桌面便签 | AIHT 2027」有标题输入框（AutomationId
`txtTitle`）、正文输入框（`txtBody`）、自动保存复选框（`chkAutoSave`）、
保存按钮（`btnSave`）和状态标签。只有点击「保存」才写 JSON 状态文件；
未点击保存时状态文件不存在。

| 任务 | 指令要点 | 通过判据 |
|---|---|---|
| D01 | 标题『桌面便签测试』，正文『从桌面窗口写入状态文件。』，点保存 | JSON: saved=true，两字段一致，autoSave=false |
| D02 | 勾选自动保存，标题『自动保存开关』，正文『测试原生复选框』，点保存 | JSON: saved=true，两字段一致，autoSave=true |

## 实测（scripted smoke，不是 LLM 成绩）

用 `pywinauto` 的 **UIA backend** 找到窗口与控件（不是坐标点击）：

- **2/2 PASS**
- 总 3.1 秒；D01 1,265ms、D02 1,802ms
- 7 次 UIA 操作：D01 set_text×2 + invoke = 3；D02 set_text×2 + toggle + invoke = 4
- 通过读取窗口写出的 JSON 状态判定；错误字段/未保存都会失败

## 口径与边界

- 这是 **Windows 原生桌面窗口 + UIA** 的脚本化 smoke，不是 LLM 成绩；
  12-25 晚的 15/18 真实模型结果仅对应原 18 题 Web 套件，**不能与桌面 2/2 混算**。
  合起来目前是 **18 Web + 2 Desktop = 20 个任务**，但桌面槽尚无模型 baseline。
- 目前仍没有原生文件对话框（打开/另存为）任务；仍没有跨应用菜单、剪贴板、
  Office、macOS AX。
- 这是独立 runner，不是现有事件驱动 planner 对桌面引擎的调用；下一步可把
  UIA 快照/动作接入统一的 snapshot/driver 接口。

复现：

```powershell
python -m pip install -r engine/requirements-desktop.txt
python scripts/build_desktop_app.py
python benchmark/run_desktop_bench.py
```
