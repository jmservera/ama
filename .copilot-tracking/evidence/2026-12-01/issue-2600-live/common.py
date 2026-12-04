"""Live demo sign-in helper (issue 2600). Reads credentials at runtime; never prints them."""
import os
APP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
rd = lambda n: open(os.path.join(home, n)).read().split("\n")[0].strip()
EMP = {"user": rd(".ama-test-user-id"), "pw": rd(".ama-test-user")}

def login(page):
    page.goto(APP + "/api/me", wait_until="domcontentloaded")
    page.fill("input[name=loginfmt]", EMP["user"]); page.click("#idSIButton9")
    page.wait_for_selector("input[name=passwd]", timeout=30000)
    page.fill("input[name=passwd]", EMP["pw"]); page.click("#idSIButton9")
    for _ in range(3):
        try:
            page.wait_for_selector("#idSIButton9, #idBtn_Back", timeout=6000)
            if page.url.startswith(APP): break
            (page.query_selector("#idSIButton9") or page.query_selector("#idBtn_Back")).click()
        except Exception:
            break
    page.wait_for_load_state("domcontentloaded")
    assert page.url.startswith(APP)

JS = """async([m,p,b])=>{const o={method:m,headers:{'Content-Type':'application/json','X-ZF-CSRF':'1'}};
 if(m==='POST')o.body=JSON.stringify(b||{});const x=await fetch(p,o);const t=await x.text();return [x.status,t]}"""

def call(page, m, p, b=None):
    import json
    s, t = page.evaluate(JS, [m, p, b])
    try: return s, json.loads(t)
    except Exception: return s, t
