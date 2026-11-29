"""Final task-state probe, issue 1288 r17. Credentials read at runtime, never printed."""
import json, os, re, time
exec(open("walk2.py").read().split("import time, datetime")[0])
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(); pg = c.new_page()
    pg.goto(APP + "/api/me", wait_until="commit", timeout=90000); login(pg); pg.goto(APP + "/", wait_until="networkidle"); PAGE = pg
    for k in range(4):
        s, j = call("GET", "/api/assistants/proposals?case_id=ZF-2025-0030")
        if s == 200: break
        time.sleep(10)
    rows = [{k: q.get(k) for k in ("state", "display_state", "reason", "attempts", "role_withheld")} | {"id8": q["id"][:8], "trigger": (q.get("dispatch") or {}).get("trigger"), "created": q.get("created_at")} for q in (scrub(j).get("proposals") or [])]
    print(s, json.dumps(rows[:6], default=str)[:1800])
    json.dump(rows, open("final.json", "w"), indent=1, default=str)
    b.close()
