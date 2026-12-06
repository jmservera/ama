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
    pg.wait_for_timeout(6000)
    def get(path):
        for _ in range(3):
            try:
                r = pg.request.get(H + path, timeout=90000)
            except Exception:
                continue
            try:
                return {"status": r.status, "json": r.json()}
            except Exception:
                return {"status": r.status}
        return {"status": "timeout"}
    a = get("/api/law/alerts"); aj = a.get("json") or {}
    homes = aj.get("homes") or []
    res["alerts_status"] = a["status"]
    res["coverage_status"] = aj.get("coverage_status")
    res["precision"] = aj.get("precision")
    res["homes"] = []
    for h in homes:
        al = h.get("alerts") or []
        res["homes"].append({"keys": sorted(h.keys()), "case": h.get("case_id") or h.get("case"), "alerts": [{k: (v if k in ("status", "card_id", "card", "version", "synthetic", "family", "kind") else None) for k, v in x.items() if k in ("status", "card_id", "card", "version", "synthetic", "family", "kind")} for x in al]})
    m = get("/api/me"); mj = m.get("json") or {}
    res["me"] = {"status": m["status"], "role": mj.get("role"), "rule_roles": mj.get("rule_roles"), "keys": sorted(mj.keys())}
    for p in ("/api/regulatory/status", "/api/regulatory/inbox"):
        r = get(p); j = r.get("json")
        res[p] = {"status": r["status"], "json": j if r["status"] != 200 or len(json.dumps(j or {})) < 1500 else "large"}
    b.close()
print(json.dumps(res, indent=1))
json.dump(res, open(OUT + "/api-probe.json", "w"), indent=1)
