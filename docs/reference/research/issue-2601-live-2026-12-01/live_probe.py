"""Live demo proof for issue 2601: resident sensor-sharing opt-in HTTP status, employee Home sensors tab, revert. Credentials are read at runtime and never printed."""
import json, os, re, time
from playwright.sync_api import sync_playwright

RES = "https://ca-resident-demo.happyriver-ace49996.uksouth.azurecontainerapps.io"
EMP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
rd = lambda n: open(os.path.join(home, n)).read().split("\n")
emp = {"user": rd(".ama-test-user-id")[0].strip(), "pw": rd(".ama-test-user")[0].strip()}
ru, rp = [x.strip() for x in rd(".ama-resident-test-user")[:2]]
EMAIL = re.compile(r"[\w.+-]+@[\w.-]+")
scrub = lambda x: json.loads(EMAIL.sub("[email]", json.dumps(x)))
CASE = "ZF-2025-0029"
res = {"posts": []}


def emp_login(page):
    page.goto(EMP + "/api/me", wait_until="domcontentloaded", timeout=120000)
    page.fill("input[name=loginfmt]", emp["user"]); page.click("#idSIButton9")
    page.wait_for_selector("input[name=passwd]", timeout=30000)
    page.fill("input[name=passwd]", emp["pw"]); page.click("#idSIButton9")
    for _ in range(3):
        try:
            page.wait_for_selector("#idSIButton9, #idBtn_Back", timeout=6000)
            if page.url.startswith(EMP):
                break
            (page.query_selector("#idSIButton9") or page.query_selector("#idBtn_Back")).click()
        except Exception:
            break
    page.wait_for_url(re.compile("^" + re.escape(EMP)), timeout=60000)
    page.goto(EMP + "/", wait_until="networkidle")


def sensors(page):
    js = "async p=>{const x=await fetch(p,{headers:{'X-ZF-CSRF':'1'}});const t=await x.text();let j;try{j=JSON.parse(t)}catch(e){j={}};return [x.status,j]}"
    s, j = page.evaluate(js, f"/api/cases/{CASE}/sensors")
    return scrub({"http": s, "state": j.get("state") or j.get("status"), "readings": len(j.get("readings") or j.get("items") or []), "keys": sorted(j)[:12]})


def tab_text(page, tag):
    tab = page.get_by_role("tab", name=re.compile("Home sensors", re.I))
    if tab.count() == 0:
        tab = page.get_by_text(re.compile("^Home sensors", re.I)).first
    tab.first.scroll_into_view_if_needed(); tab.first.click(); page.wait_for_timeout(8000)
    page.screenshot(path=f"{OUT}/employee-sensors-{tag}.png", full_page=True)
    panel = page.locator("[role=tabpanel]:visible")
    return scrub(panel.first.inner_text()[:900]) if panel.count() else scrub(page.locator("body").inner_text()[-900:])


with sync_playwright() as p:
    b = p.chromium.launch()
    ec = b.new_context(viewport={"width": 1366, "height": 1000}); ep = ec.new_page()
    emp_login(ep)
    rc = b.new_context(viewport={"width": 1366, "height": 1200}); rpg = rc.new_page()

    def on_response(r):
        if "/demo/sensor-consent" in r.url and r.request.method == "POST":
            try:
                body = scrub(r.json())
            except Exception:
                body = {}
            res["posts"].append({"t": time.strftime("%H:%M:%S", time.gmtime()), "status": r.status, "request": r.request.post_data, "state": (body.get("sensor_consent") or {}).get("state"), "error": body.get("error")})

    rpg.on("response", on_response)
    rpg.goto(RES + "/", wait_until="load", timeout=180000)
    rpg.wait_for_selector("#signin:not([hidden]), #content:not([hidden])", timeout=120000)
    if rpg.locator("#signin").is_visible():
        rpg.fill("#email", ru); rpg.fill("#password", rp); rpg.click("#signin-button")
    rpg.wait_for_selector("#content:not([hidden])", timeout=120000); rpg.wait_for_timeout(2500)
    box = rpg.locator("#sensor-consent"); sec = rpg.locator(".sensor-consent")
    res["checkbox_present"] = box.count() == 1
    res["initial_checked"] = box.is_checked()
    res["employee_before"] = sensors(ep)
    sec.scroll_into_view_if_needed(); sec.screenshot(path=f"{OUT}/resident-initial.png")
    initial = res["initial_checked"]

    def set_state(want):
        box.focus()
        if box.is_checked() != want:
            rpg.keyboard.press("Space")
        rpg.wait_for_function("()=>!document.getElementById('sensor-consent').disabled", timeout=90000)
        rpg.wait_for_timeout(1500)
        return {"checked": box.is_checked(), "status": rpg.locator("#sensor-consent-status").inner_text()}

    def seq(want):
        r = set_state(want); time.sleep(3)
        return {"resident": r, "employee": sensors(ep)}

    try:
        res["step_grant"] = seq(True)
        sec.screenshot(path=f"{OUT}/resident-granted.png")
        ep.goto(EMP + f"/app#/case/{CASE}?tab=sensors"); ep.wait_for_timeout(6000)
        res["employee_tab_text"] = tab_text(ep, "granted")
    finally:
        res["step_revert"] = seq(False)
        sec.screenshot(path=f"{OUT}/resident-reverted.png")
        ep.goto(EMP + f"/app#/case/{CASE}?tab=sensors"); ep.wait_for_timeout(6000)
        res["employee_tab_text_reverted"] = tab_text(ep, "reverted")
    rpg.reload(wait_until="load"); rpg.wait_for_selector("#content:not([hidden])", timeout=120000); rpg.wait_for_timeout(2500)
    res["reload_checked"] = rpg.locator("#sensor-consent").is_checked()
    b.close()
json.dump(res, open(f"{OUT}/live_probe.json", "w"), indent=1)
print(json.dumps(res, indent=1)[:4000])
