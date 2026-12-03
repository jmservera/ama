"""Read-only live probe for #2767: which cases Aadi Kapoor owns and what documents they hold."""
import json, os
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
    page.wait_for_load_state("load"); page.wait_for_timeout(5000)


res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={"width": 1440, "height": 900})
    pg = c.new_page()
    login(pg)
    res["role"] = c.request.get(H + "/api/me", timeout=120000).json()["user"]["role"]
    items = c.request.get(H + "/api/cases", timeout=120000).json()
    items = items.get("items", items) if isinstance(items, dict) else items
    res["cases_total"] = len(items)
    res["owner_keys"] = sorted(items[0].keys()) if items else []
    mine = [i for i in items if "Aadi" in json.dumps({k: i.get(k) for k in ("owner", "owner_name", "owner_code")})]
    res["aadi_cases"] = len(mine)
    rows = []
    for it in mine:
        d = c.request.get(f"{H}/api/cases/{it['id']}", timeout=120000).json()
        rows.append({"id": it["id"], "owner": d.get("owner"), "owner_code": d.get("owner_code"),
                     "docs": [(x.get("kind"), x.get("generated")) for x in d.get("documents", [])],
                     "checklist": [(x["kind"], x["present"]) for x in d.get("checklist", [])]})
    res["rows"] = rows
    b.close()
json.dump(res, open(f"{OUT}/probe-aadi-cases-result.json", "w"), indent=2)
print(json.dumps({k: v for k, v in res.items() if k != "rows"}), len(rows))
