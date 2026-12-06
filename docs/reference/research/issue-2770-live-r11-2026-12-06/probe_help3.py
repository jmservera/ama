"""Live probe for #2770 C3: staff chat and regulatory chat on an alerted case. Sign-in values read at run time, never printed."""
import json, os
from playwright.sync_api import sync_playwright
H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
u = open(home + "/.ama-test-user-id").read().strip()
p = open(home + "/.ama-test-user").read().strip()
JS = """async ([path, body]) => {
  const r = await fetch(path, {method: 'POST', credentials: 'same-origin',
    headers: {'Content-Type': 'application/json', 'X-ZF-CSRF': '1'}, body: JSON.stringify(body)});
  let j = null; try { j = await r.json(); } catch (e) {}
  return {status: r.status, json: j};
}"""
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
    pg.wait_for_timeout(4000)
    pg.goto(H + "/app"); pg.wait_for_timeout(3000)
    st = pg.request.get(H + "/api/chat/regulatory/status")
    res["regulatory_status"] = {"status": st.status, "body": (st.text() or "")[:300]}
    t = pg.evaluate(JS, ["/api/chat/threads", {"case_id": "ZF-2025-0031"}])
    tid = (t["json"] or {}).get("id")
    res["thread_status"] = t["status"]
    a = pg.evaluate(JS, [f"/api/chat/threads/{tid}/ask", {"content": "Which regulatory alert card is raised on this home and who is the named alert owner?", "skill": "general"}])
    j = a["json"] or {}
    res["staff_ask"] = {"status": a["status"], "kind": j.get("kind"), "model": j.get("model"), "reply": str(j.get("reply") or j.get("error"))[:1500], "routing": json.dumps(j.get("routing"))[:300] if j.get("routing") else None}
    s = json.dumps(res, indent=1); assert u not in s and p not in s
    b.close()
print(s); open(OUT + "/probe_help3.json", "w").write(s)
