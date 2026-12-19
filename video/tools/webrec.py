"""Record real browser footage of a live web app: CDP screencast -> constant-fps MP4.
A drawn cursor follows the real mouse, clicks ripple, and a caption bar shows the current step."""
import base64, subprocess, time, math, random

OVERLAY = r"""
(() => {
  if (window.__ov) return; window.__ov = 1;
  const add = () => {
    ['__cur','__cap','__chap'].forEach(id => document.querySelectorAll('#' + id).forEach(e => e.remove()));
    const c = document.createElement('div'); c.id = '__cur';
    c.innerHTML = '<svg width="34" height="40" viewBox="0 0 17 20"><path d="M1 1 L1 16 L5 12.5 L8 19 L10.5 18 L7.6 11.6 L13 11.6 Z" fill="#111" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, {position:'fixed', left:'0', top:'0', zIndex:2147483647, pointerEvents:'none', transform:'translate(-2px,-2px)'});
    const cap = document.createElement('div'); cap.id = '__cap';
    Object.assign(cap.style, {position:'fixed', left:'50%', bottom:'28px', transform:'translateX(-50%)', zIndex:2147483646, pointerEvents:'none',
      font:"600 28px 'DejaVu Sans', sans-serif", color:'#f2f4f8', background:'rgba(17,20,28,.92)', padding:'12px 26px', borderRadius:'10px',
      boxShadow:'0 8px 30px rgba(0,0,0,.35)', display:'none', whiteSpace:'nowrap'});
    const ch = document.createElement('div'); ch.id = '__chap';
    Object.assign(ch.style, {position:'fixed', left:'22px', bottom:'30px', zIndex:2147483646, pointerEvents:'none',
      font:"700 15px 'DejaVu Sans Mono', monospace", letterSpacing:'.14em', color:'#fff', background:'rgba(17,20,28,.75)', padding:'7px 11px', borderRadius:'6px'});
    document.documentElement.append(c, cap, ch);
    const st = JSON.parse(sessionStorage.__ov || '{"x":960,"y":540,"cap":"","chap":""}');
    window.__setCur = (x, y) => { c.style.left = x + 'px'; c.style.top = y + 'px'; st.x = x; st.y = y; sessionStorage.__ov = JSON.stringify(st); };
    window.__setCap = (t) => { cap.textContent = t; cap.style.display = t ? 'block' : 'none'; st.cap = t; sessionStorage.__ov = JSON.stringify(st); };
    window.__setChap = (t) => { ch.textContent = t; ch.style.display = t ? 'block' : 'none'; st.chap = t; sessionStorage.__ov = JSON.stringify(st); };
    window.__ripple = (x, y) => { const r = document.createElement('div');
      Object.assign(r.style, {position:'fixed', left:(x-22)+'px', top:(y-22)+'px', width:'44px', height:'44px', borderRadius:'50%',
        border:'3px solid #ff9f1c', zIndex:2147483645, pointerEvents:'none', transition:'all .45s ease-out', opacity:'1'});
      document.documentElement.append(r); requestAnimationFrame(() => { r.style.transform = 'scale(1.8)'; r.style.opacity = '0'; });
      setTimeout(() => r.remove(), 600); };
    window.__setCur(st.x, st.y); window.__setCap(st.cap); window.__setChap(st.chap);
  };
  if (document.documentElement) add(); else document.addEventListener('DOMContentLoaded', add);
  document.addEventListener('DOMContentLoaded', () => { if (!document.getElementById('__cur')) { window.__ov = 0; } });
})();
"""

class Rec:
    def __init__(self, page, fps=30):
        self.page, self.fps, self.frames = page, fps, []
        self.x, self.y = 700, 400
        page.context.add_init_script(OVERLAY)
        self.cdp = page.context.new_cdp_session(page)
        self.cdp.on("Page.screencastFrame", self._frame)

    def _frame(self, e):
        self.frames.append((time.monotonic(), base64.b64decode(e["data"])))
        try: self.cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})
        except Exception: pass

    def start(self):
        self.ensure()
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": 1920, "maxHeight": 1080, "everyNthFrame": 1})
        self.t0 = time.monotonic()

    def ensure(self):
        try: self.page.evaluate(OVERLAY.replace("if (window.__ov) return;", "if (document.getElementById('__cur')) return;"))
        except Exception: pass

    def wait(self, s):
        end = time.monotonic() + s
        while time.monotonic() < end:
            self.page.wait_for_timeout(50)
            self._nudge()

    def _nudge(self):
        # keeps the screencast emitting frames even when the page is still
        try: self.page.evaluate("document.getElementById('__cur') && (document.getElementById('__cur').style.opacity = (Math.random()*0.001+0.999))")
        except Exception: pass

    def cap(self, text, chap=None):
        self.ensure(); self.page.evaluate("t => window.__setCap && __setCap(t)", text)
        if chap is not None: self.page.evaluate("t => window.__setChap && __setChap(t)", chap)

    def move(self, x, y, dur=0.7):
        self.ensure()
        x0, y0 = self.x, self.y; n = max(8, int(dur * 40))
        for i in range(1, n + 1):
            k = i / n; k = k * k * (3 - 2 * k)
            px, py = x0 + (x - x0) * k, y0 + (y - y0) * k - math.sin(math.pi * k) * 30
            self.page.mouse.move(px, py)
            try: self.page.evaluate(f"window.__setCur && __setCur({px},{py})")
            except Exception: pass
            self.page.wait_for_timeout(int(dur * 1000 / n))
        self.x, self.y = x, y

    def to(self, locator, dur=0.7, dx=0.5, dy=0.5):
        locator.scroll_into_view_if_needed(timeout=8000)
        b = locator.bounding_box()
        self.move(b["x"] + b["width"] * dx, b["y"] + b["height"] * dy, dur)

    def click(self, locator, dur=0.7, after=0.6, real=False, **kw):
        self.to(locator, dur, **kw)
        try: self.page.evaluate(f"window.__ripple && __ripple({self.x},{self.y})")
        except Exception: pass
        self.page.wait_for_timeout(180)
        if real: locator.click(force=True)
        else: self.page.mouse.click(self.x, self.y)
        self.page.wait_for_timeout(int(after * 1000))
        self.ensure()
        try: self.page.evaluate(f"window.__setCur && __setCur({self.x},{self.y})")
        except Exception: pass

    def type(self, locator, text, cps=14):
        self.click(locator, after=0.2)
        for ch in text:
            self.page.keyboard.type(ch); self.page.wait_for_timeout(int(1000 / cps * random.uniform(0.6, 1.4)))

    def stop(self, out, crf=18):
        self.cdp.send("Page.stopScreencast")
        fr = self.frames
        t_end = time.monotonic()
        n = int((t_end - fr[0][0]) * self.fps)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(self.fps), "-c:v", "mjpeg", "-i", "-",
                               "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2",
                               "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        j = 0
        for i in range(n):
            t = fr[0][0] + i / self.fps
            while j + 1 < len(fr) and fr[j + 1][0] <= t: j += 1
            ff.stdin.write(fr[j][1])
        ff.stdin.close(); ff.wait()
        print(f"wrote {out}: {n / self.fps:.1f}s from {len(fr)} screencast frames")
