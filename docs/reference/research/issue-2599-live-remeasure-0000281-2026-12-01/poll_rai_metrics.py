"""Poll GET /api/assistants/rai-metrics every 5 minutes until it is not blocked (issue 2599).
Credentials are read at runtime and never printed."""
import json, os, sys, time
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
u = open(home + "/.ama-test-user-id").read().strip()
p = open(home + "/.ama-test-user").read().strip()
LIMIT_MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 100


def login(page):
    page.goto(H + "/sign-in", timeout=90000)
    for _ in range(4):
        try:
            if page.locator("input[name=loginfmt]").is_visible(timeout=3000):
                page.fill("input[name=loginfmt]", u); page.click("input[type=submit]"); page.wait_for_timeout(1500)
            if page.locator("input[name=passwd]").is_visible(timeout=3000):
                page.fill("input[name=passwd]", p); page.click("input[type=submit]"); page.wait_for_timeout(2000)
            if page.locator("#idBtn_Back").is_visible(timeout=2000):
                page.click("#idBtn_Back"); page.wait_for_timeout(2000)
        except Exception:
            pass
    page.wait_for_load_state("networkidle")


end = time.monotonic() + LIMIT_MIN * 60
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    pg = c.new_page()
    login(pg)
    while True:
        rm = c.request.get(H + "/api/assistants/rai-metrics", timeout=120000)
        rj = rm.json() if rm.ok else {}
        row = {"at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "http": rm.status,
               "state": rj.get("status"), "persisted": rj.get("persisted"), "metrics": rj.get("metrics")}
        with open(OUT + "/rai-metrics-poll.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        if rj.get("status") not in (None, "blocked") or time.monotonic() > end:
            pg.goto(H + "/app#/ai-observability")
            pg.wait_for_timeout(6000)
            pg.screenshot(path=OUT + "/ui-ai-observability-final.png")
            print(row)
            break
        time.sleep(300)
