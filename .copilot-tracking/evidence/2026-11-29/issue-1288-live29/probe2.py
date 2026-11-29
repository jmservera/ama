"""Read-only: rai-metrics and guard telemetry after the model call (issue 1288, r16). Credentials read at runtime, never printed."""
import json, os, re, sys, time
exec(open("live_probe.py").read().split("res = {}")[0])
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1366, "height": 2600}); pg = c.new_page()
    pg.goto(APP + "/api/me", wait_until="commit", timeout=90000); login(pg); pg.goto(APP + "/", wait_until="networkidle"); PAGE = pg
    for name, path in (("rai_metrics", "/api/assistants/rai-metrics"),):
        s, j = call("GET", path); res[name] = {"status": s, "body": scrub(j)}
    b.close()
json.dump(res, open("probe2.json", "w"), indent=1)
print(json.dumps(res)[:800])
