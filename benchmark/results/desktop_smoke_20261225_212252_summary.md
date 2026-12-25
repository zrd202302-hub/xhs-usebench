# XHS-Desktop-Smoke run `20261225_212252`

- controller: desktop_scripted_smoke (pywinauto UIA, NOT an LLM baseline)
- separate from the 18-task Web benchmark
- passed: 2/2
- total duration: 3.0s
- total UIA actions: 7

| task | result | duration_ms | UIA actions | detail | error |
|---|---|---:|---:|---|---|
| D01 | PASS | 1297.7 | 3 | title='桌面便签测试', body='从桌面窗口写入状态文件。', autoSave=False, saved=True |  |
| D02 | PASS | 1710.6 | 4 | title='自动保存开关', body='测试原生复选框', autoSave=True, saved=True |  |
