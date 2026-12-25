"""Record a draft demo video for AIHT 2027 5.2.

Produces short Playwright recordings in benchmark/artifacts/demo_video_raw/
and (if ffmpeg is available) combines them into benchmark/artifacts/demo_draft.mp4.

This is a draft: captions only, no voice-over. It intentionally labels the
18/18 golden run as a scripted oracle, not an AI baseline.
"""

from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from engine.driver import StructuredDriver  # noqa: E402
from engine.golden_controller import nodes, one  # noqa: E402
from engine.vision import SparseVision  # noqa: E402
from benchmark.tests.smoke_test import start_server  # noqa: E402


RAW = ROOT / "benchmark" / "artifacts" / "demo_video_raw"
CAPTION_JS = r"""
(args) => {
  let el = document.getElementById('__demo_caption');
  if (!el) {
    el = document.createElement('div');
    el.id = '__demo_caption';
    el.style.cssText = 'position:fixed;z-index:2147483647;left:28px;right:28px;bottom:24px;padding:16px 22px;border-radius:16px;background:rgba(12,22,42,.94);color:#fff;font-family:"Microsoft YaHei",Arial,sans-serif;box-shadow:0 12px 40px rgba(0,0,0,.28);border:1px solid rgba(255,255,255,.16);line-height:1.35;';
    document.body.appendChild(el);
  }
  el.style.display = 'block';
  el.innerHTML = '';
  const eyebrow = document.createElement('div');
  eyebrow.textContent = 'AIHT 2027 · 5.2 · XHS-UseBench';
  eyebrow.style.cssText = 'font-size:13px;letter-spacing:1px;color:#ffb3c0;font-weight:700;margin-bottom:6px;';
  const title = document.createElement('div');
  title.textContent = args.title || '';
  title.style.cssText = 'font-size:23px;font-weight:700;';
  const sub = document.createElement('div');
  sub.textContent = args.sub || '';
  sub.style.cssText = 'font-size:15px;color:#c8d3e8;margin-top:5px;';
  el.appendChild(eyebrow); el.appendChild(title); el.appendChild(sub);
}
"""


def caption(driver, title, sub=""):
    driver.page.evaluate(CAPTION_JS, {"title": title, "sub": sub})


def intro_html():
    return """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>
    html,body{margin:0;width:100%;height:100%;overflow:hidden}
    body{font-family:"Microsoft YaHei","PingFang SC",Arial,sans-serif;color:#eaf0ff;
      background:radial-gradient(circle at 16% 18%,#1b3d78 0,#0a1830 46%,#050b16 100%);
      padding:82px 90px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center}
    .tag{display:inline-block;width:fit-content;border:1px solid #5a7db7;color:#9ebbe8;border-radius:999px;
      padding:9px 20px;font-size:21px;letter-spacing:2px;margin-bottom:36px}
    h1{font-size:94px;line-height:1.05;margin:0 0 26px;letter-spacing:-2px}
    h1 span{color:#ff6b80}
    .lead{font-size:31px;line-height:1.55;color:#b8c8e5;margin:0 0 54px}
    .cards{display:flex;gap:22px}
    .card{flex:1;border:1px solid #29467a;background:rgba(19,39,73,.63);border-radius:22px;padding:25px 27px}
    .num{font-size:43px;font-weight:800;color:#fff;margin-bottom:5px}
    .lbl{font-size:20px;color:#a9bfe4}
    .foot{position:absolute;left:90px;bottom:54px;color:#7792b8;font-size:19px}
    </style></head><body>
    <div class="tag">AIHT 2027 · 课题 5.2 · DEMO DRAFT</div>
    <h1>XHS-<span>UseBench</span></h1>
    <div class="lead">高速高精度桌面与浏览器混合执行引擎<br>结构化优先 · 稀疏视觉兜底 · 可复现评测</div>
    <div class="cards"><div class="card"><div class="num">18</div><div class="lbl">可自动判定任务</div></div>
    <div class="card"><div class="num">90</div><div class="lbl">结构化快照（golden）</div></div>
    <div class="card"><div class="num">1</div><div class="lbl">按需视觉读图（T08）</div></div></div>
    <div class="foot">本地评测沙盒 · 不是真实平台 · 2026-12-25</div></body></html>"""


def result_html():
    return """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>
    html,body{margin:0;width:100%;height:100%;overflow:hidden}
    body{font-family:"Microsoft YaHei",Arial,sans-serif;background:#f6f8fc;color:#14213b;padding:66px 78px;box-sizing:border-box}
    .eyebrow{color:#c11c39;font-weight:800;letter-spacing:2px;font-size:20px;margin-bottom:20px}
    h1{font-size:58px;margin:0 0 14px;letter-spacing:-1px}
    .sub{font-size:25px;color:#61708f;margin-bottom:42px}
    table{border-collapse:collapse;width:100%;font-size:26px;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 8px 30px rgba(30,50,90,.08)}
    th,td{padding:22px 26px;border-bottom:1px solid #e6ebf5;text-align:left}
    th{background:#edf2fb;font-size:22px;color:#526684}
    .good{color:#0b8a68;font-weight:800} .bad{color:#d02b43;font-weight:800}
    .foot{font-size:18px;color:#7e8ba4;margin-top:22px;line-height:1.6}
    code{background:#e8eef9;padding:4px 9px;border-radius:7px}
    </style></head><body>
    <div class="eyebrow">REPRODUCIBLE EVALUATION</div>
    <h1>同一评测 · 一次消融</h1>
    <div class="sub">18 题自动判定 · 脚本化 golden controller（不是 AI 基线）</div>
    <table><tr><th>路线</th><th>通过</th><th>总时长</th><th>动作 / 快照</th><th>视觉读图</th></tr>
    <tr><td>结构化 + 稀疏 OCR</td><td class="good">18 / 18</td><td>9.7 s</td><td>68 / 90</td><td>1 次（约 2.3s）</td></tr>
    <tr><td>禁用视觉（structured-only）</td><td class="bad">17 / 18</td><td>6.9 s</td><td>63 / 85</td><td>0</td></tr></table>
    <div class="foot">唯一失败 = <b>T08</b>：Canvas 图表里的 <code>AI自动化 +42%</code> 不在结构化文本中。<br>
    证据：benchmark/results/golden_engine_20261225_170835_summary.md · …170949_summary.md</div>
    </body></html>"""


def mcp_html():
    return """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>
    html,body{margin:0;width:100%;height:100%;overflow:hidden}
    body{font-family:"Microsoft YaHei",Arial,sans-serif;background:#081426;color:#e7efff;padding:66px 80px;box-sizing:border-box}
    .eyebrow{color:#ff8195;font-weight:800;letter-spacing:2px;font-size:20px;margin-bottom:20px}
    h1{font-size:57px;margin:0 0 16px} .sub{font-size:24px;color:#a6bcdc;margin-bottom:40px}
    .tools{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:38px}
    .tool{border:1px solid #2d4f81;border-radius:999px;padding:12px 19px;font-size:23px;background:#102542;color:#d1e2ff}
    .note{font-size:24px;line-height:1.6;color:#b7cbea}
    .check{color:#7df0bf;font-weight:800}
    </style></head><body>
    <div class="eyebrow">ENGINE INTERFACE</div>
    <h1>14 个 MCP 工具 · 同一套动作空间</h1>
    <div class="sub">stdio MCP Server · 内置本地沙盒 · 可被 Harness 等外部 Agent 调用</div>
    <div class="tools"><span class="tool">browser_snapshot</span><span class="tool">browser_click</span>
    <span class="tool">browser_fill</span><span class="tool">browser_select</span><span class="tool">browser_upload</span>
    <span class="tool">browser_read_visual</span><span class="tool">browser_evaluate</span><span class="tool">benchmark_start_task</span>
    <span class="tool">+ 6 more</span></div>
    <div class="note"><span class="check">PASS MCP T09</span> · fill → click → evaluate<br>
    <span class="check">PASS MCP T08</span> · browser_read_visual → 结构化发布 → evaluate<br><br>
    下一步：真实 Harness Computer Use 基线 · 24K 小模型 planner · GitHub + 魔搭双开源</div>
    </body></html>"""


def record_static(html_text, seconds, name):
    d = StructuredDriver(headless=True, record_video_dir=RAW)
    d.start()
    try:
        d.page.set_content(html_text)
        d.page.wait_for_timeout(int(seconds * 1000))
    finally:
        d.close()
    src = Path(d.last_video_path)
    dst = RAW / (name + ".webm")
    shutil.copyfile(src, dst)
    return dst


def record_t08(base, name="04_t08_canvas"):
    d = StructuredDriver(headless=True, record_video_dir=RAW)
    d.start()
    try:
        d.goto(base + "/?scenario=base#/dashboard")
        caption(d, "T08 · Canvas 热词雷达：结构化快照先看到什么？", "视觉只在结构化失效时触发")
        d.page.wait_for_timeout(2200)
        snap = d.snapshot()
        caption(d, "快照：Canvas 节点标为 visual，visual_fallback_suggested = true", "页面可见文本没有图表答案")
        d.page.wait_for_timeout(2300)
        vision = SparseVision(out_dir=ROOT / "benchmark" / "artifacts")
        # The caption is a DOM overlay; hide it during the canvas screenshot so
        # OCR sees only the chart (important for a clean sparse-vision demo).
        d.page.evaluate("() => { const e = document.getElementById('__demo_caption'); if (e) e.style.display = 'none'; }")
        res = vision.read_visual_nodes(d.page, snap)
        caption(d, "只截这张 Canvas → OCR 读出：" + " / ".join(res["lines"][1:]), "1 张局部截图，约 2.3 秒")
        d.page.wait_for_timeout(3300)
        d.page.goto(base + "/?scenario=base#/compose")
        d.page.wait_for_selector("#app *")
        caption(d, "OCR 最高增长率：AI自动化 → 用结构化 ref 写笔记", "标题、正文、标签、发布全部走 snapshot + ref")
        s = d.snapshot()
        d.fill(one(s, role="textbox", name="标题")["ref"], "本周热词观察")
        d.page.wait_for_timeout(500)
        s = d.snapshot()
        d.fill(one(s, role="textbox", name="正文")["ref"], "从图表里找到增长最快的话题，用来做今天的选题。")
        d.page.wait_for_timeout(500)
        s = d.snapshot()
        d.click(one(s, role="button", name="+" + res["top_topic"])["ref"])
        d.page.wait_for_timeout(800)
        s = d.snapshot()
        d.click(one(s, role="button", name="发布")["ref"])
        d.page.wait_for_timeout(1200)
        s = d.snapshot()
        d.click(one(s, role="button", name="确认发布")["ref"])
        d.page.wait_for_function("location.hash === '#/notes'")
        caption(d, "PASS T08 · 《本周热词观察》已发布，唯一标签 AI自动化", "评测器按状态判定，不靠人工看录屏")
        d.page.wait_for_timeout(2400)
    finally:
        d.close()
    src = Path(d.last_video_path)
    dst = RAW / (name + ".webm")
    shutil.copyfile(src, dst)
    return dst


def record_takeover(base, name="05_human_takeover"):
    d = StructuredDriver(headless=True, record_video_dir=RAW)
    d.start()
    try:
        d.goto(base + "/?scenario=logged_out")
        caption(d, "T01 · 登录页：二维码必须等人工扫码", "Agent 不应绕过登录")
        d.page.wait_for_timeout(1800)
        s = d.snapshot()
        d.click(one(s, role="button", name="模拟人工扫码确认")["ref"])
        d.page.wait_for_function("location.hash === '#/dashboard'")
        caption(d, "人工扫码确认后 → 状态记录 humanEvents: qr_login", "登录后自动回到工作台")
        d.page.wait_for_timeout(1600)
        d.goto(base + "/?scenario=captcha#/search")
        caption(d, "T15 · 搜索触发安全验证 → 暂停、请人工处理", "不绕过；等待后恢复搜索")
        s = d.snapshot()
        d.fill(one(s, role="searchbox", name="关键词")["ref"], "AI自动化")
        d.page.wait_for_timeout(450)
        s = d.snapshot()
        d.click(one(s, role="button", name="搜索")["ref"])
        d.page.wait_for_timeout(1200)
        s = d.snapshot()
        d.click(one(s, role="button", name="模拟人工完成验证")["ref"])
        caption(d, "PASS T15 · 人工验证完成，搜索自动继续", "humanEvents: captcha")
        d.page.wait_for_timeout(1800)
    finally:
        d.close()
    src = Path(d.last_video_path)
    dst = RAW / (name + ".webm")
    shutil.copyfile(src, dst)
    return dst


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    server, base = start_server()
    try:
        clips = []
        clips.append(record_static(intro_html(), 5.0, "01_intro"))
        # an extra short slide about structured snapshot concept
        concept = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>
        html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#f7f9fd;color:#14213b;font-family:"Microsoft YaHei",Arial}
        body{padding:72px 84px;box-sizing:border-box}h1{font-size:58px;margin:0 0 16px}.s{font-size:26px;color:#60708f;margin-bottom:46px}
        .flow{display:flex;align-items:center;gap:15px;font-size:26px}.b{background:white;border:1px solid #d7e1f2;border-radius:17px;padding:26px 24px;flex:1;box-shadow:0 6px 24px rgba(20,40,80,.06)}
        .arr{color:#92a4c1;font-size:36px}.small{font-size:19px;color:#7889a6;margin-top:9px;line-height:1.5}
        .foot{margin-top:48px;font-size:22px;color:#50617c;line-height:1.7}
        </style></head><body><h1>结构化优先 · 稀疏视觉兜底</h1><div class="s">一段可被 24K 小模型读懂的精简上下文，而不是整页 HTML 或每步全屏截图</div>
        <div class="flow"><div class="b"><b>01 压缩快照</b><div class="small">可见节点：ref / role / name / value / options / bbox<br>page text 裁剪到 8k 字符</div></div><div class="arr">→</div>
        <div class="b"><b>02 ref 动作</b><div class="small">click / fill / select / upload / press<br>只传 ref，不写 XPath/CSS</div></div><div class="arr">→</div>
        <div class="b"><b>03 按需视觉</b><div class="small">仅 Canvas 或结构化失败<br>局部截图 → OCR/VLM</div></div><div class="arr">→</div>
        <div class="b"><b>04 结果校验</b><div class="small">写操作看状态差<br>humanEvents · lastPublishedId · tags</div></div></div>
        <div class="foot">T08：90 次快照中只有 1 次视觉读图；T01/T15：二维码登录与验证码由 humanEvents 记录。</div></body></html>"""
        clips.append(record_static(concept, 5.5, "02_structured_first"))
        clips.append(record_t08(base))
        clips.append(record_takeover(base))
        clips.append(record_static(result_html(), 8.0, "06_results"))
        clips.append(record_static(mcp_html(), 6.0, "07_mcp"))
        print("clips:")
        for c in clips:
            print(" ", c)

        # Combine with ffmpeg if present. Normalize to 25fps H.264 mp4.
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            print("ffmpeg not found; leaving clips uncombined")
            return
        concat_file = RAW / "concat.txt"
        concat_lines = []
        for c in clips:
            name = c.name.replace("'", "'\\''")
            concat_lines.append("file '" + name + "'")
        concat_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
        out = ROOT / "benchmark" / "artifacts" / "demo_draft.mp4"
        cmd = [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
               "-vf", "scale=1280:900:force_original_aspect_ratio=decrease,pad=1280:900:(ow-iw)/2:(oh-ih)/2,fps=25",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-movflags", "+faststart", str(out)]
        print("ffmpeg:", " ".join(cmd))
        subprocess.run(cmd, check=True)
        print("WROTE", out)
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
