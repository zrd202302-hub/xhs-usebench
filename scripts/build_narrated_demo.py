"""Add a Chinese narration track to the 49s draft + the v0.4 results slide.

Requires the webm clips produced by ``scripts/record_demo.py`` and the
``08_v04_results.webm`` clip (recording code below), plus ffmpeg and a Chinese
Windows SAPI voice (Microsoft Huihui Desktop).
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import wave
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "benchmark" / "artifacts" / "demo_video_raw"
OUT = ROOT / "benchmark" / "artifacts" / "demo_v04_narrated.mp4"
VOICE = "Microsoft Huihui Desktop"

# (clip stem, narration text). Target duration is read from the actual clip.
SEGMENTS = [
    ("01_intro", "AIHT 2027 课题5.2，XHS-UseBench：结构化优先、稀疏视觉兜底的混合执行引擎。"),
    ("02_structured_first", "每步只给模型紧凑的节点快照；点击、填写只传 ref；只有画布节点才截局部图、走 OCR。"),
    ("04_t08_canvas", "T08：快照先发现画布节点。只截一张柱状图，OCR 读出增长率最高的 AI自动化；再用结构化动作写笔记、加唯一标签、发布并确认。"),
    ("05_human_takeover", "遇到二维码或验证码，系统暂停并交还人工；humanEvents 记录扫码与验证，完成后继续搜索。"),
    ("06_results", "这是早期的脚本化对照：完整引擎十八题全过，禁用视觉只失败 T08。请注意，它不是 AI 成绩。"),
    ("07_mcp", "同一套动作空间还封装为十四个 MCP 工具，外部 Agent 可以直接调用。"),
    ("08_v04_results", "最新结果：真实 Qwen 二点五 一点五 B，从六题提升到十五题。二十五次模型调用，两万六千七百一十六个 token；两次完整复跑逐题一致。另有两条原生 Windows 桌面测试通过。"),
]

PS1 = r"""
param([string]$TextPath, [string]$OutPath, [int]$Rate)
Add-Type -AssemblyName System.Speech
$text = [IO.File]::ReadAllText($TextPath, [Text.Encoding]::UTF8)
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice("Microsoft Huihui Desktop")
$s.Rate = $Rate
$s.SetOutputToWaveFile($OutPath)
$s.Speak($text)
$s.Dispose()
"""


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("command failed: " + " ".join(map(str, cmd)) + "\n" + r.stderr[:1000])
    return r


def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)])
    return float(r.stdout.strip())


def read_pcm(path):
    with wave.open(str(path), "rb") as w:
        assert w.getsampwidth() == 2 and w.getnchannels() == 1
        rate = w.getframerate()
        data = w.readframes(w.getnframes())
    return rate, data


def synth(text, out, rate, tmpdir, ps1):
    text_path = tmpdir / "narr.txt"
    text_path.write_text(text, encoding="utf-8")
    run(["pwsh", "-NoProfile", "-File", str(ps1), str(text_path), str(out), str(rate)])
    return duration(out)


def main():
    clips = []
    for stem, _text in SEGMENTS:
        p = RAW / (stem + ".webm")
        if not p.exists():
            raise SystemExit("missing clip: " + str(p) + " (run scripts/record_demo.py first)")
        clips.append(p)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg not found")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="demo_narr_"))
    try:
        ps1 = tmp / "tts.ps1"
        ps1.write_text(PS1, encoding="utf-8")

        total_frames = bytearray()
        pcm_rate = None
        chosen = []
        for (stem, text), clip in zip(SEGMENTS, clips):
            target = duration(clip) - 0.25
            wav = tmp / (stem + ".wav")
            d = None
            used_rate = None
            for rate in range(0, 11):
                d = synth(text, wav, rate, tmp, ps1)
                used_rate = rate
                if d <= target:
                    break
            if d is None or d > target:
                raise RuntimeError(f"narration for {stem} too long: {d:.2f}s > target {target:.2f}s")
            # normalize to 16-bit mono 24k for splicing
            norm = tmp / (stem + "_norm.wav")
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
                 "-ar", "24000", "-ac", "1", "-sample_fmt", "s16", str(norm)])
            rate_hz, pcm = read_pcm(norm)
            if pcm_rate is None:
                pcm_rate = rate_hz
            target_samples = int(duration(clip) * pcm_rate)
            need = target_samples - (len(pcm) // 2)
            if need < 0:
                raise RuntimeError(f"narration {stem} exceeds clip after resample")
            total_frames += pcm + (b"\x00\x00" * need)
            chosen.append((stem, round(duration(clip), 2), round(d, 2), used_rate, round(need / pcm_rate, 2)))
        audio = tmp / "narration.wav"
        with wave.open(str(audio), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(pcm_rate)
            w.writeframes(bytes(total_frames))

        concat = tmp / "concat.txt"
        concat.write_text("\n".join("file '" + str(c).replace("'", "'\\''") + "'" for c in clips) + "\n",
                          encoding="utf-8")
        silent = tmp / "video_silent.mp4"
        run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-vf", "scale=1280:900:force_original_aspect_ratio=decrease,pad=1280:900:(ow-iw)/2:(oh-ih)/2,fps=25",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-movflags", "+faststart", str(silent)])
        run([ffmpeg, "-y", "-i", str(silent), "-i", str(audio), "-c:v", "copy",
             "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(OUT)])
        for stem, clipdur, dur, rate, pad in chosen:
            print(f"{stem}: clip {clipdur}s, narration {dur}s at rate {rate}, pad {pad}s")
        print("WROTE", OUT, f"duration {duration(OUT):.2f}s")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
