"""Correlate the sensors view with the model-request snapshot, issue 1288 r17. Credentials read at runtime, never printed."""
import json, os, re, time
exec(open("walk2.py").read().split("import time, datetime")[0])
H = "ZF-2025-0030"


def ids(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(k, str) and k.startswith("sensor:"):
                acc.add(k)
            ids(v, acc)
    elif isinstance(o, list):
        for v in o:
            ids(v, acc)
    elif isinstance(o, str) and o.startswith("sensor:"):
        acc.add(o)


res = {}
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(); pg = c.new_page()
    pg.goto(APP + "/api/me", wait_until="commit", timeout=90000); login(pg); pg.goto(APP + "/", wait_until="networkidle"); PAGE = pg
    s, j = call("GET", f"/api/cases/{H}/sensors"); res["sensors_status"] = s; view = scrub(j); acc_v = set(); ids(view, acc_v)
    print("view", s, len(acc_v), flush=True); res["view_ids"] = sorted(acc_v); res["view_keys"] = list(view.keys())[:30]
    s, j = call("POST", "/api/assistants/quality-evidence/invoke", {"case_id": H})
    res["invoke"] = [s, {k: scrub(j).get(k) for k in ("id", "state", "reason")}]
    print("invoke", res["invoke"], flush=True); tid = scrub(j).get("id"); q = None
    for i in range(24):
        time.sleep(15); print("poll", i, flush=True)
        s, j = call("GET", f"/api/assistants/proposals?case_id={H}")
        qs = [x for x in (scrub(j).get("proposals") or []) if x.get("id") == tid]
        if qs and qs[0].get("state") not in ("pending", "leased"):
            q = qs[0]; break
    res["task"] = None if q is None else {k: q.get(k) for k in ("state", "display_state", "reason", "role_withheld", "role_withheld_reason", "review_flag", "dispatch", "envelope")}
    if q:
        acc_s = set(); ids(q.get("snapshot"), acc_s); res["snapshot_ids"] = sorted(acc_s)
        res["identical"] = sorted(acc_s) == sorted(acc_v); res["snap_not_in_view"] = sorted(acc_s - acc_v); res["view_not_in_snap"] = sorted(acc_v - acc_s)
        res["output_shape"] = shape(q.get("output"))
    json.dump(res, open("corr.json", "w"), indent=1, default=str)
    print(json.dumps(res, default=str)[:3500])
    b.close()
