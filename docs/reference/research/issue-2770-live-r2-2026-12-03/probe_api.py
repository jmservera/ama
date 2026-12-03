"""Read-only API probe for #2770 using a browser session; sign-in values are read at run time and never printed."""
import json, os, sys
from playwright.sync_api import sync_playwright

H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
u = open(home + "/.ama-test-user-id").read().strip()
p = open(home + "/.ama-test-user").read().strip()
res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_context().new_page()
    pg.goto(H + "/sign-in")
    for _ in range(4):
        try:
            if pg.locator("input[name=loginfmt]").is_visible(timeout=3000):
                pg.fill("input[name=loginfmt]", u); pg.click("input[type=submit]"); pg.wait_for_timeout(1500)
            if pg.locator("input[name=passwd]").is_visible(timeout=3000):
                pg.fill("input[name=passwd]", p); pg.click("input[type=submit]"); pg.wait_for_timeout(2000)
            if pg.locator("#idBtn_Back").is_visible(timeout=2000):
                pg.click("#idBtn_Back"); pg.wait_for_timeout(2000)
        except Exception:
            pass
    pg.wait_for_load_state("networkidle")
    def get(path):
        r = pg.request.get(H + path, timeout=60000)
        try:
            return {"status": r.status, "json": r.json()}
        except Exception:
            return {"status": r.status}
    a = get("/api/law/alerts")
    res["alerts"] = {"status": a["status"], "keys": sorted(a.get("json", {}).keys()) if isinstance(a.get("json"), dict) else None,
                     "coverage_status": a.get("json", {}).get("coverage_status"), "alert_count": len(a.get("json", {}).get("alerts", a.get("json", {}).get("homes", [])) or []),
                     "precision_total": (a.get("json", {}).get("precision") or {}).get("total")}
    c = get("/api/law/cards")
    cj = c.get("json")
    cards = cj if isinstance(cj, list) else (cj or {}).get("cards", [])
    res["cards"] = [{"id": x.get("id") or x.get("card_id"), "version": x.get("version"), "state": x.get("state") or x.get("status"), "has_check": bool(x.get("check"))} for x in cards]
    s = get("/api/law/sources")
    sj = s.get("json"); srcs = sj if isinstance(sj, list) else (sj or {}).get("sources", [])
    from collections import Counter
    res["source_review_status"] = dict(Counter(x.get("review_status") for x in srcs))
    m = get("/api/me")
    mj = m.get("json") or {}
    res["me"] = {"role": mj.get("role"), "rule_roles": mj.get("rule_roles"), "capabilities": mj.get("capabilities")}
    b.close()
print(json.dumps(res, indent=1))
json.dump(res, open(OUT + "/api-probe.json", "w"), indent=1)
