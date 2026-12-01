"""Restore the test resident to consent-withheld and read the employee Home sensors state. Credentials are read at runtime and never printed."""
import json, os, re, sys, time
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RES = "https://ca-resident-demo.happyriver-ace49996.uksouth.azurecontainerapps.io"
EMP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
OUTFILE = sys.argv[1] if len(sys.argv) > 1 else "revert_probe.json"
home = os.path.expanduser("~")
rd = lambda n: open(os.path.join(home, n)).read().split("\n")
emp = {"user": rd(".ama-test-user-id")[0].strip(), "pw": rd(".ama-test-user")[0].strip()}
ru, rp = [x.strip() for x in rd(".ama-resident-test-user")[:2]]
CASE = "ZF-2025-0029"
res = {"posts": []}

with sync_playwright() as p:
    b = p.chromium.launch()
    ep = b.new_context(viewport={"width": 1366, "height": 1000}).new_page()
    ep.goto(EMP + "/api/me", wait_until="domcontentloaded", timeout=120000)
    ep.fill("input[name=loginfmt]", emp["user"]); ep.click("#idSIButton9")
    ep.wait_for_selector("input[name=passwd]", timeout=30000)
    ep.fill("input[name=passwd]", emp["pw"]); ep.click("#idSIButton9")
    for _ in range(3):
        try:
            ep.wait_for_selector("#idSIButton9, #idBtn_Back", timeout=6000)
            if ep.url.startswith(EMP):
                break
            (ep.query_selector("#idSIButton9") or ep.query_selector("#idBtn_Back")).click()
        except Exception:
            break
    ep.wait_for_url(re.compile("^" + re.escape(EMP)), timeout=60000)
    ep.goto(EMP + "/", wait_until="networkidle")

    def sensors():
        js = "async p=>{const x=await fetch(p,{headers:{'X-ZF-CSRF':'1'}});const t=await x.text();let j;try{j=JSON.parse(t)}catch(e){j={}};return [x.status,j]}"
        s, j = ep.evaluate(js, f"/api/cases/{CASE}/sensors")
        return {"http": s, "state": j.get("state") or j.get("status"), "readings": len(j.get("readings") or j.get("items") or [])}

    rpg = b.new_context(viewport={"width": 1366, "height": 1200}).new_page()

    def on_response(r):
        if "/demo/sensor-consent" in r.url and r.request.method == "POST":
            res["posts"].append({"t": time.strftime("%H:%M:%S", time.gmtime()), "status": r.status, "request": r.request.post_data})

    rpg.on("response", on_response)
    rpg.goto(RES + "/", wait_until="load", timeout=180000)
    rpg.wait_for_selector("#signin:not([hidden]), #content:not([hidden])", timeout=120000)
    if rpg.locator("#signin").is_visible():
        rpg.fill("#email", ru); rpg.fill("#password", rp); rpg.click("#signin-button")
    rpg.wait_for_selector("#content:not([hidden])", timeout=120000); rpg.wait_for_timeout(2500)
    box = rpg.locator("#sensor-consent"); sec = rpg.locator(".sensor-consent")
    res["checked_at_load"] = box.is_checked()
    res["employee_before"] = sensors()
    for attempt in range(1, 4):
        if not box.is_checked():
            break
        box.focus(); rpg.keyboard.press("Space")
        rpg.wait_for_function("()=>!document.getElementById('sensor-consent').disabled", timeout=120000)
        rpg.wait_for_timeout(1500)
        res.setdefault("attempts", []).append({"n": attempt, "checked": box.is_checked(), "status": rpg.locator("#sensor-consent-status").inner_text()})
        if box.is_checked():
            time.sleep(20)
    time.sleep(3)
    res["employee_after"] = sensors()
    sec.scroll_into_view_if_needed(); sec.screenshot(path=f"{OUT}/resident-reverted.png")
    ep.goto(EMP + f"/app#/case/{CASE}?tab=sensors"); ep.wait_for_timeout(6000)
    tab = ep.get_by_role("tab", name=re.compile("Home sensors", re.I))
    if tab.count() == 0:
        tab = ep.get_by_text(re.compile("^Home sensors", re.I)).first
    tab.first.scroll_into_view_if_needed(); tab.first.click(); ep.wait_for_timeout(8000)
    ep.screenshot(path=f"{OUT}/employee-sensors-reverted.png", full_page=True)
    panel = ep.locator("[role=tabpanel]:visible")
    res["employee_tab_text_fresh_load"] = (panel.first.inner_text()[:500] if panel.count() else ep.locator("body").inner_text()[-500:])
    rpg.reload(wait_until="load"); rpg.wait_for_selector("#content:not([hidden])", timeout=120000); rpg.wait_for_timeout(2500)
    res["reload_checked"] = rpg.locator("#sensor-consent").is_checked()
    b.close()
json.dump(res, open(f"{OUT}/{OUTFILE}", "w"), indent=1)
print(json.dumps(res, indent=1))
