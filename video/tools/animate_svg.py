#!/usr/bin/env python3
"""Animate an inkwire SVG (draw-on, in script order) and encode a 1920x1080 MP4.

usage: animate_svg.py in.svg out.mp4 [--build 7] [--hold 5] [--fps 30] [--tag "label"]
"""
import argparse, pathlib, subprocess
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("svg"); ap.add_argument("out")
ap.add_argument("--build", type=float, default=7); ap.add_argument("--hold", type=float, default=5)
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--tag", default="")
a = ap.parse_args()

svg = pathlib.Path(a.svg).read_text()
html = """<!doctype html><html><head><meta charset=utf-8><style>
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#fff}
#wrap svg{width:1920px;height:1080px;display:block}
#tag{position:fixed;right:34px;bottom:26px;font:600 20px/1 'DejaVu Sans Mono',monospace;letter-spacing:.08em;
color:#555;background:rgba(255,255,255,.85);padding:8px 14px;border-radius:6px;border:1px solid #ddd}
</style></head><body><div id=wrap>""" + svg + """</div><div id=tag>""" + a.tag + """</div>
<script>
const svg = document.querySelector('#wrap svg');
const W = +svg.getAttribute('width'), H = +svg.getAttribute('height');
svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
const NS = 'http://www.w3.org/2000/svg';
let defs = svg.querySelector('defs'); if (!defs) { defs = document.createElementNS(NS, 'defs'); svg.prepend(defs); }
const items = [...svg.children].filter(e => {
  const t = e.tagName.toLowerCase();
  if (t === 'defs' || t === 'style') return false;
  if (t === 'rect' && +e.getAttribute('width') === W && +e.getAttribute('height') === H) return false;
  return true;
});
const anim = items.map((el, i) => {
  const bb = el.getBBox();
  const tag = el.tagName.toLowerCase();
  const only = el.children.length === 1 ? el.children[0] : null;
  const text = el.querySelector('text') !== null || tag === 'text';
  const stroked = (tag === 'path' || (only && only.tagName === 'path')) && !text;
  const p = tag === 'path' ? el : only;
  if (stroked && p.getAttribute('fill') === 'none' && p.getAttribute('stroke') && p.getAttribute('stroke') !== 'none') {
    const L = p.getTotalLength(); p.style.strokeDasharray = L; p.style.strokeDashoffset = L;
    return { kind: 'dash', p, L, bb };
  }
  const soft = /url\\(#soft\\)/.test(el.getAttribute('filter') || '') || (el.getAttribute('opacity') && tag === 'polygon');
  if (soft) { el.style.opacity = 0; return { kind: 'fade', el, base: 1, bb }; }
  const pad = 40, cp = document.createElementNS(NS, 'clipPath'), r = document.createElementNS(NS, 'rect');
  cp.id = 'cp' + i; cp.setAttribute('clipPathUnits', 'userSpaceOnUse');
  const vert = bb.height > bb.width * 1.6 && !text;
  r.setAttribute('x', bb.x - pad); r.setAttribute('y', bb.y - pad);
  r.setAttribute('width', vert ? bb.width + 2 * pad : 0); r.setAttribute('height', vert ? 0 : bb.height + 2 * pad);
  cp.appendChild(r); defs.appendChild(cp); el.setAttribute('clip-path', `url(#cp${i})`);
  return { kind: 'wipe', r, vert, bb, pad, text };
});
// timing: each item gets a duration by size; starts are staggered across the build time
const BUILD = %BUILD%;
const dur = anim.map(x => x.kind === 'fade' ? 0.5 : Math.min(0.9, 0.25 + Math.max(x.bb.width, x.bb.height) / 2400));
const n = anim.length, last = Math.max(...dur);
const step = n > 1 ? (BUILD - last) / (n - 1) : 0;
const ease = t => t < 0 ? 0 : t > 1 ? 1 : 1 - Math.pow(1 - t, 2.2);
window.setT = (t) => anim.forEach((x, i) => {
  const k = ease((t - i * step) / dur[i]);
  if (x.kind === 'dash') x.p.style.strokeDashoffset = x.L * (1 - k);
  else if (x.kind === 'fade') x.el.style.opacity = k;
  else if (x.vert) x.r.setAttribute('height', (x.bb.height + 2 * x.pad) * k);
  else x.r.setAttribute('width', (x.bb.width + 2 * x.pad) * k);
});
window.setT(0);
</script></body></html>""".replace("%BUILD%", str(a.build))

total = int((a.build + a.hold) * a.fps)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(a.fps), "-c:v", "png", "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(a.fps), a.out], stdin=subprocess.PIPE)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.set_content(html); pg.wait_for_timeout(300)
    for f in range(total):
        pg.evaluate(f"setT({f / a.fps})")
        ff.stdin.write(pg.screenshot(type="png"))
    b.close()
ff.stdin.close(); ff.wait()
print("wrote", a.out, total, "frames")
