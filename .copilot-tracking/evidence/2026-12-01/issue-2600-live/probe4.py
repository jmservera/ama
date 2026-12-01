from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context().new_page(); login(pg)
    for n in (5, 5, 3):
        s, r = call(pg, "POST", "/api/ai/priority", {"n": n})
        print(n, s, r.get("source"), r.get("validated"), r.get("fallback_reason"), r.get("origin"), len(r.get("hazard_ids") or []))
    b.close()
