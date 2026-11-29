"""Read-only live demo quality sensor probe, r15 (issue 1288); never invokes the assistant. Credentials read at runtime, never printed."""
import json, os, re, sys
from playwright.sync_api import sync_playwright

APP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
rd = lambda n: open(os.path.join(home, n)).read().split("\n")
emp = {"user": rd(".ama-test-user-id")[0].strip(), "pw": rd(".ama-test-user")[0].strip()}
EMAIL = re.compile(r"[\w.+-]+@[\w.-]+")


def scrub(x):
    return json.loads(EMAIL.sub("[email]", json.dumps(x)))


def login(page):
    page.wait_for_selector("input[name=loginfmt]", timeout=30000)
    page.fill("input[name=loginfmt]", emp["user"]); page.wait_for_timeout(1500); page.click("#idSIButton9")
    page.wait_for_selector("input[name=passwd]", state="visible", timeout=30000); page.wait_for_timeout(2000)
    page.fill("input[name=passwd]", emp["pw"]); page.wait_for_timeout(1000); page.click("#idSIButton9")
    try:
        page.wait_for_selector("text=Stay signed in", timeout=20000); page.wait_for_timeout(1000)
        page.click("#idSIButton9")
    except Exception:
        pass
    page.wait_for_url(re.compile("^" + re.escape(APP)), timeout=60000)


def call(method, path, body=None):
    js = """async([m,p,b])=>{const o={method:m,headers:{'Content-Type':'application/json','X-ZF-CSRF':'1'}};
      if(m==='POST')o.body=JSON.stringify(b||{});const x=await fetch(p,o);const t=await x.text();
      let j;try{j=JSON.parse(t)}catch(e){j={_text_len:t.length}};return [x.status,j]}"""
    return PAGE.evaluate(js, [method, path, body])


def shape(j, depth=0):
    if isinstance(j, dict):
        return {k: (shape(v, depth + 1) if depth < 2 else type(v).__name__) for k, v in list(j.items())[:40]}
    if isinstance(j, list):
        return [len(j), shape(j[0], depth + 1) if j else None]
    return j if isinstance(j, (int, bool, type(None))) or len(str(j)) < 80 else "str"


import time
HOMES = ["ZF-2025-0029","ZF-2025-0030","ZF-2025-0031","ZF-2025-0032","ZF-2025-0041"]
res = {"polls": []}
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1366, "height": 2600}); pg = c.new_page()
    pg.goto(APP + "/api/me", wait_until="commit", timeout=90000); login(pg); pg.goto(APP + "/", wait_until="networkidle"); PAGE = pg
    res["sensors"] = {}
    for h in HOMES:
        s, j = call("GET", f"/api/cases/{h}/sensors"); res["sensors"][h] = {"status": s, "body": scrub(j)}
    json.dump(res, open(os.path.join(OUT, "walk.json"), "w"), indent=1)
    for i in range(int(os.environ.get("POLLS", "8"))):
        s, m = call("GET", "/api/assistants/rai-metrics")
        row = {"t": time.strftime("%H:%M:%SZ", time.gmtime()), "metrics": scrub(m).get("metrics")}
        res["polls"].append(row); print(row, flush=True)
        if row["metrics"] and row["metrics"].get("tokens", 0) > 0 and i >= 1: break
        time.sleep(45)
    res["tasks"] = {}
    for h in HOMES:
        for path in (f"/api/assistants/proposals?case_id={h}",):
            s, j = call("GET", path); res["tasks"][h + " " + path] = {"status": s, "body": scrub(j)}
    b.close()
json.dump(res, open(os.path.join(OUT, "walk.json"), "w"), indent=1)
