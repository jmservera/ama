import json, sys, time
from playwright.sync_api import sync_playwright
B = "https://employee.zavahomes.org.uk"
JS = """async ([m,p,b])=>{const t=performance.now();const r=await fetch(p,{method:m,headers:{'X-ZF-CSRF':'1','Content-Type':'application/json'},body:b?JSON.stringify(b):undefined,credentials:'same-origin'});const x=await r.text();return [r.status,(performance.now()-t)/1000,x]}"""
qs = sys.argv[1:] or ["What is the funding blocker for ZF-2025-0029?"]
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(storage_state="/tmp/z2684/state.json", viewport={"width":1440,"height":900}); pg = c.new_page()
    pg.goto(B + "/app", wait_until="domcontentloaded", timeout=90000)
    st, dt, x = pg.evaluate(JS, ["GET", "/healthz", None]); print("healthz", st, round(dt, 2))
    for q in qs:
        st, dt, x = pg.evaluate(JS, ["POST", "/api/chat/threads", {"case_id": "ZF-2025-0029"}]); print("thread", st, round(dt,2), x[:200])
        tid = json.loads(x).get("id") or json.loads(x).get("thread_id")
        st, dt, x = pg.evaluate(JS, ["POST", f"/api/chat/threads/{tid}/messages", {"content": q}])
        print("msg", st, round(dt, 2)); 
        try:
            j = json.loads(x); print(json.dumps({k: j.get(k) for k in j if k not in ("receipt",)}, indent=1)[:3500]); print("receipt", json.dumps(j.get("receipt"))[:600])
        except Exception: print(x[:800])
