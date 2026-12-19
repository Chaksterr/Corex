import sys; sys.path.insert(0, "/home/abid/Documents/Corex/video/tools")
from playwright.sync_api import sync_playwright
from webrec import Rec
CH = "05 · MONITORING"
with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={"width": 1600, "height": 900}, device_scale_factor=1.2)
    pg = c.new_page(); r = Rec(pg)
    pg.goto("http://192.168.56.10:3000/d/slurm-corex?orgId=1&refresh=5s&from=now-20m&to=now")
    pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(3000)
    r.start(); r.cap("Grafana, live: 4 users submit 16 CPU-heavy jobs at once", CH); r.wait(5)
    def panel(title):
        return pg.locator(f"[data-testid*='Panel header {title}'], section[aria-label*='{title}']").first
    for title, cap in [("CPUs allocated by SLURM", "All 4 CPUs busy, the rest of the jobs wait"),
                       ("Jobs over time", "The queue grows, then drains as jobs finish"),
                       ("Running jobs per team", "Running jobs per team, next to past usage (fair-share)"),
                       ("CPU usage per compute node", "Both compute nodes at full CPU")]:
        try:
            loc = panel(title); r.cap(cap); r.to(loc, dur=0.8, dx=0.6, dy=0.55); r.wait(5)
        except Exception as e: print(title, e)
    r.cap("Refreshes every 5 s, no login needed to view"); r.wait(5)
    r.stop("/home/abid/Documents/Corex/video/clips/grafana.mp4")
    b.close()
