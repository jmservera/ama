"""Six timed GET /api/assistants/proposals calls plus rai-metrics and a UI screenshot (issue 2599).
Credentials are read at runtime and never printed."""
import json, os, time
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
u = open(home + "/.ama-test-user-id").read().strip()
p = open(home + "/.ama-test-user").read().strip()


def login(page):
    page.goto(H + "/sign-in")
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


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


result = {"calls": []}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    pg = c.new_page()
    login(pg)
    me = c.request.get(H + "/api/me")
    result["me_status"] = me.status
    if me.ok:
        j = me.json()
        result["role"] = j.get("role") or j.get("roles")
    for i in range(6):
        t0 = time.monotonic(); start = now()
        r = c.request.get(H + "/api/assistants/proposals", timeout=180000)
        body = r.body()
        dt = time.monotonic() - t0
        n = None
        try:
            d = json.loads(body); n = len(d.get("proposals", d.get("tasks", d))) if isinstance(d, (dict, list)) else None
        except Exception:
            pass
        result["calls"].append({"n": i + 1, "start_utc": start, "status": r.status, "seconds": round(dt, 2), "bytes": len(body), "items": n})
        print(result["calls"][-1], flush=True)
    t0 = time.monotonic()
    rm = c.request.get(H + "/api/assistants/rai-metrics", timeout=120000)
    rj = rm.json() if rm.ok else {}
    result["rai_metrics"] = {"status": rm.status, "seconds": round(time.monotonic() - t0, 2), "state": rj.get("status"), "persisted": rj.get("persisted"), "metrics_null": rj.get("metrics") is None, "at_utc": now()}
    print(result["rai_metrics"], flush=True)
    t0 = time.monotonic()
    pg.goto(H + "/app#/assistants")
    try:
        pg.wait_for_load_state("networkidle", timeout=60000)
    except Exception:
        pass
    pg.wait_for_timeout(3000)
    pg.screenshot(path=OUT + "/ui-assistants.png")
    pg.goto(H + "/app#/ai-observability")
    pg.wait_for_timeout(5000)
    pg.screenshot(path=OUT + "/ui-ai-observability.png")
    result["observability_table_rows"] = pg.locator("table tbody tr").count()
json.dump(result, open(OUT + "/probe-result.json", "w"), indent=1)
