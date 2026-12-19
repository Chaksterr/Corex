#!/usr/bin/env python3
"""Render a real asciinema v2 recording to a 1920x1080 MP4 with xterm.js.

usage: cast2mp4.py in.cast out.mp4 [--idle 1.2] [--speed 1] [--speedmap "0:1,300:40"]
       [--title "..."] [--chapter "..."] [--captions caps.json] [--tail 2.5] [--start 0] [--end inf]
captions.json: [{"match": "text in output" | "at": out_seconds, "text": "caption"}]
Time is only compressed (idle gaps capped, sections sped up); a badge shows the speed whenever it is > 1x.
"""
import argparse, json, pathlib, subprocess, math
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("cast"); ap.add_argument("out")
ap.add_argument("--idle", type=float, default=1.2); ap.add_argument("--speed", type=float, default=1)
ap.add_argument("--speedmap", default=""); ap.add_argument("--title", default=""); ap.add_argument("--chapter", default="")
ap.add_argument("--captions"); ap.add_argument("--tail", type=float, default=2.5); ap.add_argument("--head", type=float, default=0.6)
ap.add_argument("--start", type=float, default=0); ap.add_argument("--end", type=float, default=math.inf)
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--badge", default=""); ap.add_argument("--font", type=float, default=0)
a = ap.parse_args()
HERE = pathlib.Path(__file__).resolve().parent

lines = pathlib.Path(a.cast).read_text().splitlines()
hdr = json.loads(lines[0]); cols, rows = hdr["width"], hdr["height"]
ev = [json.loads(l) for l in lines[1:] if l.strip()]
ev = [e for e in ev if e[1] == "o"]
smap = sorted([tuple(map(float, x.split(":"))) for x in a.speedmap.split(",") if x]) or [(0.0, a.speed)]
def speed_at(t):
    s = smap[0][1]
    for t0, sp in smap:
        if t >= t0: s = sp
    return s
# input time -> output time
out, prev_in, t_out, pre = [], None, a.head, ""
for t, _, d in ev:
    if t < a.start: pre += d; continue
    if t > a.end: break
    if prev_in is None: prev_in = t
    gap = min(t - prev_in, a.idle * speed_at(t)) / speed_at(t)
    t_out += gap; prev_in = t
    out.append((t_out, d, speed_at(t)))
total = t_out + a.tail
caps = []
if a.captions:
    acc = ""
    for c in json.loads(pathlib.Path(a.captions).read_text()):
        if "at" in c: caps.append((c["at"], c["text"]))
        else:
            hit = next((to for to, d, _ in out if c["match"] in d), None)
            if hit is None:  # match across chunk borders
                buf = ""
                for to, d, _ in out:
                    buf = (buf + d)[-400:]
                    if c["match"] in buf: hit = to; break
            if hit is not None: caps.append((hit, c["text"]))
            else: print("caption not matched:", c["match"])
    caps.sort()

xterm_js = (HERE / "node_modules/@xterm/xterm/lib/xterm.js").read_text()
xterm_css = (HERE / "node_modules/@xterm/xterm/css/xterm.css").read_text()
font = a.font or min(1780 / (cols * 0.61), 800 / (rows * 1.32))
html = f"""<!doctype html><html><head><meta charset=utf-8><style>{xterm_css}
html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:#0b0d12;font-family:'DejaVu Sans',sans-serif}}
#win{{position:absolute;left:50%;top:44px;transform:translateX(-50%);background:#14171f;border-radius:14px;
  box-shadow:0 20px 60px rgba(0,0,0,.55);border:1px solid #262b36;overflow:hidden}}
#bar{{height:40px;display:flex;align-items:center;padding:0 16px;gap:8px;background:#1b1f29;border-bottom:1px solid #262b36}}
.d{{width:13px;height:13px;border-radius:50%}}
#ttl{{flex:1;text-align:center;color:#9aa3b5;font:500 17px 'JetBrainsMono Nerd Font Mono',monospace;margin-right:60px}}
#term{{padding:14px 18px 16px}}
.xterm-viewport{{overflow:hidden!important;background:#14171f!important}}
#cap{{position:absolute;left:0;right:0;bottom:30px;text-align:center}}
#cap span{{display:inline-block;color:#f2f4f8;font:600 31px 'DejaVu Sans',sans-serif;background:rgba(20,23,31,.92);
  padding:12px 26px;border-radius:10px;border:1px solid #2f3646;transition:none}}
#chap{{position:absolute;left:36px;bottom:40px;color:#6e7891;font:700 16px 'DejaVu Sans Mono',monospace;letter-spacing:.14em}}
#spd{{position:absolute;right:36px;bottom:40px;color:#0b0d12;background:#ffb547;font:700 19px 'DejaVu Sans Mono',monospace;
  padding:7px 12px;border-radius:7px;display:none}}
</style></head><body>
<div id=win><div id=bar><span class=d style="background:#ff5f57"></span><span class=d style="background:#febc2e"></span>
<span class=d style="background:#28c840"></span><div id=ttl>{a.title}</div></div><div id=term></div></div>
<div id=cap><span style="display:none"></span></div><div id=chap>{a.chapter}</div><div id=spd></div>
<script>{xterm_js}</script><script>const BADGE = {json.dumps(a.badge)};</script>
<script>
const term = new Terminal({{cols:{cols},rows:{rows},fontSize:{font:.2f},fontFamily:"'JetBrainsMono Nerd Font Mono', 'DejaVu Sans Mono', monospace",
  lineHeight:1.12, allowProposedApi:true, cursorBlink:false, scrollback:0,
  theme:{{background:'#14171f',foreground:'#d7dce6',cursor:'#d7dce6',black:'#1b1f29',red:'#ff6b6b',green:'#5fd38d',yellow:'#ffcb6b',
  blue:'#6aa6ff',magenta:'#c792ea',cyan:'#5ed3e0',white:'#d7dce6',brightBlack:'#6e7891',brightRed:'#ff8a8a',brightGreen:'#7ee2a4',
  brightYellow:'#ffd98a',brightBlue:'#8dbbff',brightMagenta:'#d7a8f0',brightCyan:'#86e4ee',brightWhite:'#ffffff'}}}});
term.open(document.getElementById('term'));
window.feed = (s) => new Promise(r => term.write(s, r));
window.setCap = (t) => {{ const e = document.querySelector('#cap span'); e.style.display = t ? 'inline-block' : 'none'; e.textContent = t; }};
window.setSpd = (s) => {{ const e = document.getElementById('spd'); e.style.display = s > 1.01 ? 'block' : 'none'; e.textContent = BADGE || ('\u00d7' + s + ' speed'); if (BADGE) e.style.display = 'block'; }};
</script></body></html>"""

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(a.fps), "-c:v", "png", "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.set_content(html); pg.wait_for_timeout(500)
    if pre: pg.evaluate("s => feed(s)", pre)
    i, ci, last, cur_cap, cur_spd = 0, 0, None, None, None
    nframes = int(total * a.fps)
    for f in range(nframes):
        t = f / a.fps; chunk = ""; spd = cur_spd or smap[0][1]
        while i < len(out) and out[i][0] <= t:
            chunk += out[i][1]; spd = out[i][2]; i += 1
        cap = None
        for ct, txt in caps:
            if ct <= t: cap = txt
        dirty = bool(chunk) or cap != cur_cap or spd != cur_spd or last is None
        if chunk: pg.evaluate("s => feed(s)", chunk)
        if cap != cur_cap: pg.evaluate("c => setCap(c)", cap or ""); cur_cap = cap
        if spd != cur_spd: pg.evaluate("s => setSpd(s)", spd); cur_spd = spd
        if dirty: last = pg.screenshot(type="png")
        ff.stdin.write(last)
    b.close()
ff.stdin.close(); ff.wait()
print(f"wrote {a.out}: {total:.1f}s, {cols}x{rows}")
