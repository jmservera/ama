"""Live proof for #2767 (pass 2): seeded documents and automatic async analysis on the demo app.

Credentials are read at runtime and never printed. Only counts, statuses and screenshots are recorded.
"""
import json, os, time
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
import base64
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={"width": 1440, "height": 1000})
    pg = c.new_page()
    login(pg)
    cid = "ZF-2025-0331"
    payload = {"name": "live-async-proof.txt", "kind": "Design", "source": "Synthetic live proof", "source_version": "1",
               "reason": "Issue 2767 async timing proof",
               "data": base64.b64encode(b"Synthetic retrofit design and specification. Measures schedule: 1 loft insulation.").decode()}
    t0 = time.monotonic()
    pg.goto(f"{H}/app#/case/{cid}")
    pg.wait_for_load_state("load")
    t0 = time.monotonic()
    status = pg.evaluate("""async ([url, body]) => (await fetch(url, {method: "POST",
        headers: {"Content-Type": "application/json", "X-ZF-CSRF": "1"}, body})).status""",
        [f"/api/cases/{cid}/upload", json.dumps(payload)])
    class R: pass
    r = R(); r.status = status
    res["upload_status"] = r.status
    res["upload_seconds"] = round(time.monotonic() - t0, 2)
    states = []
    if r.status != 200:
        json.dump(res, open(f"{OUT}/live-async-result.json", "w"), indent=2); print(res); raise SystemExit(1)
    for _ in range(80):
        rows = c.request.get(f"{H}/api/cases/{cid}/doc-analysis", timeout=120000).json()["documents"]
        mine = [x for x in rows if x["name"] == "live-async-proof.txt"]
        st = mine[-1]["state"] if mine else "absent"
        states.append((round(time.monotonic() - t0, 1), st))
        if st not in ("queued", "running", "absent"):
            res["summary_source"] = mine[-1].get("summary_source")
            res["gap_outcome"] = (mine[-1].get("gap") or {}).get("outcome")
            res["gap_reason"] = (mine[-1].get("gap") or {}).get("reason")
            break
        time.sleep(2)
    res["state_timeline"] = states
    b.close()
json.dump(res, open(f"{OUT}/live-async-result.json", "w"), indent=2)
print(json.dumps(res))
