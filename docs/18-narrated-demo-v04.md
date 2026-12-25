# v0.4 带中文旁白 Demo（62 秒）

日期：2026-12-25 21:25（UTC+8）  
成片：`benchmark/artifacts/demo_v04_narrated.mp4`  
字幕：`benchmark/artifacts/demo_v04_narrated.srt`  

## 成片规格

- 1280×900，H.264 + AAC，62.04 秒，约 2.5MB
- 在原 49.12 秒字幕草稿的 6 段后面追加 12.92 秒「v0.4 最新真实结果」画面
- 7 段中文旁白由 Windows SAPI（Microsoft Huihui Desktop）合成；每段按片段时长
  自动选择可容纳的最低语速，再以静音补齐到片长，没有跨段叠音
- 旁白音量：mean −24.0 dB，max −0.3 dB（ffmpeg volumedetect）
- 抽帧：`benchmark/artifacts/demo_v04_result_frame.png`

## 时间线

| 开始–结束 | 画面 | 旁白 |
|---|---|---|
| 0–4.84s | XHS-UseBench 介绍 | 定位 |
| 4.84–10.16s | 结构化优先 · 稀疏视觉兜底 | 快照、ref、按需视觉 |
| 10.16–26.96s | T08 Canvas → OCR → 发布 | 混合流程示例 |
| 26.96–35.44s | T01/T15 人工接管 | 扫码/验证码交还人工 |
| 35.44–43.28s | golden vs 无视觉消融 | 明确“脚本化不是 AI 成绩” |
| 43.28–49.12s | 14 个 MCP 工具 | 统一动作空间 |
| 49.12–62.04s | **v0.4 最新真实结果** | 真实 1.5B：6/18→15/18、25 次调用、26,716 token、两次复跑一致 |

## 复现

```powershell
python scripts/record_demo.py                  # 生成原 6 段 webm + 49s 草稿
python - <<'PY'                                 # 需先录 v0.4 结果段（本次已录）
# 用 scripts/record_demo.record_static 对 docs/assets/demo_v04_results.html 录 13s
PY
python scripts/build_narrated_demo.py
```

实际录制 v0.4 结果段：

```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path('scripts').resolve()))
from record_demo import record_static
html = Path('docs/assets/demo_v04_results.html').read_text(encoding='utf-8')
record_static(html, 13.0, '08_v04_results')
```

## 边界

- 这是 62 秒带旁白 Demo，不是原计划的 3 分钟完整版；前 49 秒是早期 v0.1 草稿。
- 原画面含早期 golden 18/18 数字，旁白与末段画面已明确说明它不是 AI 成绩；
  最新真实结果是末段 v0.4 的 15/18。
- TTS 是机器合成旁白，不是真人录音；没有重录 V5 的运行过程，只新增结果卡片。
- 原 `demo_draft.mp4` 保留为历史草稿。
