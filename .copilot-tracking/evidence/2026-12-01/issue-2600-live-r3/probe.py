"""Live probe of the four AI tasks as the Programme Manager; structural output only, credentials read at runtime."""
from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context().new_page(); login(pg)
    s, me = call(pg, "GET", "/api/me"); print("me", s, me.get("role"))
    for path, body in (("/api/ai/priority", {"n": 5}),):
        for i in range(3):
            s, r = call(pg, "POST", path, body)
            print(path, s, {k: r.get(k) for k in ("source", "validated", "fallback_reason", "validation_failure", "release_denied")} if isinstance(r, dict) else str(r)[:200])
            print(" usage", r.get("usage") if isinstance(r, dict) else None)
    pg.screenshot(path="probe.png")
    b.close()
