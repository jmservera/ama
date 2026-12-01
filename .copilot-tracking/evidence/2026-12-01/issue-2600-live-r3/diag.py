"""Diagnose live priority validation: structural facts only (credentials read at runtime, never printed)."""
import json
from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context().new_page(); login(pg)
    s, me = call(pg, "GET", "/api/me"); print("me", s, me.get("role"))
    s, r = call(pg, "POST", "/api/ai/priority", {"n": 5})
    print("post", s, {k: r.get(k) for k in ("source", "validated", "fallback_reason", "origin", "release_denied", "n")})
    hz = r.get("hazard_ids") or []; det = r.get("deterministic") or []
    print("hazard_ids", hz, "det", det)
    print("usage", r.get("usage"), "latency", r.get("latency_ms"), "keys", sorted(r.keys()))
    out = r.get("ai_output")
    print("ai_output type", type(out).__name__, "len", len(str(out or "")))
    try:
        got = json.loads(out)
        print("json items", len(got), [(g.get("case_id"), len(g.get("cites") or []), len(str(g.get("reason", "")))) for g in got])
        print("shown_ids", [g.get("case_id") for g in got], "hazards_missing", sorted(set(hz) - {g.get("case_id") for g in got}))
        print("cites sample", [g.get("cites") for g in got][:5])
    except Exception as e:
        print("parse", type(e).__name__); print(str(out)[:600])
    b.close()
