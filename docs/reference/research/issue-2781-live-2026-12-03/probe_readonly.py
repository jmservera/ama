"""Read-only live probe for #2781: GET only through the signed-in staff session; credentials read at runtime, never printed. Usage: python probe_readonly.py /api/path ..."""
import json, os, sys
from playwright.sync_api import sync_playwright
H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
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
        except Exception: pass
    page.wait_for_load_state("load"); page.wait_for_timeout(5000)
out={}
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width":1440,"height":900}); pg=c.new_page(); login(pg)
    for path in sys.argv[1:]:
        r=c.request.get(H+path, timeout=120000)
        try: out[path]=r.json()
        except Exception: out[path]={"status":r.status,"text":r.text()[:300]}
    b.close()
json.dump(out,open("/tmp/probe-out.json","w"))
print({k:(type(v).__name__, list(v.keys())[:40] if isinstance(v,dict) else len(v)) for k,v in out.items()})
