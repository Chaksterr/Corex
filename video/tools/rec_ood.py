import sys; sys.path.insert(0, "/home/abid/Documents/Corex/video/tools")
from playwright.sync_api import sync_playwright
from webrec import Rec
BASE = "https://192.168.56.10"
CH = "04 · OPEN ONDEMAND"
with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={"width": 1440, "height": 810}, device_scale_factor=4/3, ignore_https_errors=True,
                      http_credentials={"username": "ahmed", "password": "Corex2026!"})
    pg = c.new_page(); r = Rec(pg)
    pg.goto(BASE + "/pun/sys/dashboard"); pg.wait_for_load_state("networkidle")
    r.start(); r.cap("Logged in as ahmed with his Linux password (PAM, HTTPS)", CH); r.wait(3.5)
    # Files
    r.cap("Files: the shared NFS folder, written by the compute nodes")
    r.click(pg.locator("nav a:has-text('Files')").first, after=0.8); r.wait(0.8)
    pg.goto(BASE + "/pun/sys/dashboard/files/fs//shared/ahmed"); pg.wait_for_load_state("networkidle"); r.ensure(); r.wait(1.5)
    rows = pg.locator("table tbody tr")
    for i in range(min(4, rows.count())):
        r.to(rows.nth(i), dur=0.35); r.wait(0.25)
    r.wait(1.5)
    # Job Composer
    r.cap("Job Composer: create a job from a template and submit it")
    r.click(pg.locator("nav a:has-text('Jobs')").first, after=0.6)
    r.to(pg.locator("a.dropdown-item:has-text('Job Composer')").first, dur=0.5); r.wait(0.4)
    pg.goto(BASE + "/pun/sys/myjobs"); pg.wait_for_load_state("networkidle"); r.ensure(); r.wait(1.2)
    r.wait(1.5)
    end = pg.locator(".joyride-tip-guide .joyride-close-tip").filter(visible=True)
    if end.count(): r.click(end.first, after=0.6)
    nj = pg.locator("#new_job_button")
    if pg.locator(".btn-group.open #new_job_button").count() == 0:
        r.click(nj, after=0.6)
    else:
        r.to(nj, dur=0.5); r.wait(0.4)
    tmpl = pg.locator("a[href='/pun/sys/myjobs/create_default']")
    r.to(tmpl, dur=0.5); pg.evaluate(f"window.__ripple && __ripple({r.x},{r.y})"); tmpl.click(force=True)
    pg.wait_for_load_state("networkidle"); r.ensure(); r.wait(2)
    r.click(pg.locator("button:has-text('Submit'):visible, a:has-text('Submit'):visible").first, after=1.0)
    r.cap("Submitted to SLURM: the job gets an ID and a status")
    r.wait(5)
    # Active Jobs
    r.cap("Active Jobs: the web squeue, every team's jobs")
    pg.goto(BASE + "/pun/sys/dashboard"); pg.wait_for_load_state("networkidle"); r.ensure(); r.wait(0.8)
    r.click(pg.locator("nav a:has-text('Jobs')").first, after=0.6)
    r.click(pg.locator("a.dropdown-item:has-text('Active Jobs')").first, after=0.5)
    pg.wait_for_load_state("networkidle"); r.ensure(); r.wait(1)
    try:
        r.click(pg.locator("button:has-text('Your Jobs')").first, after=0.6, real=True)
        r.click(pg.locator("#filter-id-all a").first, after=3.0, real=True)
    except Exception as e: print("filter:", e)
    r.wait(3)
    rows = pg.locator("#job_status_table tbody tr")
    for i in range(min(6, rows.count())):
        r.to(rows.nth(i), dur=0.3, dx=0.3); r.wait(0.2)
    r.wait(2.5)
    r.stop("/home/abid/Documents/Corex/video/clips/ood.mp4")
    b.close()
