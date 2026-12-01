import json
from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context().new_page(); login(pg)
    s, r = call(pg, "GET", "/api/ai/priority"); rec = r.get("recommendation") or {}
    print(s, {k: (v if not isinstance(v,(list,dict)) else type(v).__name__) for k,v in rec.items() if k!="ai_output"})
    print("ai_output:", str(rec.get("ai_output"))[:1500])
    print("det", rec.get("deterministic"))
    b.close()
