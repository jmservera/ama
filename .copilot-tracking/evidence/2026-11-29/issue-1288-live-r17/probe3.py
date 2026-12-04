"""Status probe (issue 1288 r17). Credentials read at runtime, never printed."""
import json, os, sys
exec(open("walk2.py").read().split("import time, datetime")[0])
import time
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1366, "height": 1100}); pg = c.new_page()
    pg.goto(APP + "/api/me", wait_until="commit", timeout=90000); login(pg); pg.goto(APP + "/", wait_until="networkidle"); PAGE = pg
    t = time.time()
    for path in ("/api/me", "/api/assistants/rai-metrics", "/api/assistants/proposals?case_id=ZF-2025-0030"):
        s, j = call("GET", path); print(path, s, json.dumps(scrub(j))[:300] if s != 200 else "ok", round(time.time() - t), flush=True)
    b.close()
