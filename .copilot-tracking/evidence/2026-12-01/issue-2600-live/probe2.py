import json, sys
from playwright.sync_api import sync_playwright
from common import *
CID = "ZF-2025-0031"
def brief(x, depth=0):
    """Print only origin labels, never content."""
    if not isinstance(x, dict): return str(x)[:80]
    keys = ("source", "model", "reason", "release_denied", "validated", "tokens", "usage", "origin", "task", "release")
    out = {k: x[k] for k in keys if k in x and not isinstance(x[k], (dict, list))}
    for k in ("ai", "recommendation", "usage", "meta"):
        if isinstance(x.get(k), dict): out[k] = brief(x[k], 1)
    return out
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context().new_page(); login(pg)
    s, a = call(pg, "GET", "/api/assistants"); print("assistants", s)
    s, d = call(pg, "GET", f"/api/cases/{CID}"); print("case", s)
    docs = [(x["id"], x["name"], x.get("ai_derivative")) for x in d.get("documents", []) if "demo-assessment" in x.get("name", "")] if isinstance(d, dict) else []
    print("fixture docs", docs)
    s, r = call(pg, "GET", "/api/briefing"); print("briefing", s, brief(r))
    s, r = call(pg, "POST", "/api/ai/priority", {"n": 5}); print("priority", s, brief(r))
    s, r = call(pg, "POST", f"/api/cases/{CID}/funding-draft", {}); print("funding_draft", s, brief(r))
    for did, n, der in docs[-1:]:
        s, r = call(pg, "POST", f"/api/cases/{CID}/read-doc", {"id": did, "ai_derivative": "synthetic_safe"}); print("read_document", s, brief(r))
    s, c = call(pg, "GET", "/api/continuity"); print("continuity", s, {k: (v if not isinstance(v, (dict, list)) else type(v).__name__) for k, v in c.items()} if isinstance(c, dict) else c)
    b.close()
