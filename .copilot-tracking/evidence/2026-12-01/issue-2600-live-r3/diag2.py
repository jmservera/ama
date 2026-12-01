"""Structural priority fields only (counts, no text)."""
from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context().new_page(); login(pg)
    s, r = call(pg, "POST", "/api/ai/priority", {"n": 5})
    print(s, "dropped_uncited", r.get("dropped_uncited"), "items", len(r.get("items") or []), "final", len(r.get("final_items") or []),
          "failure", r.get("validation_failure"), "reason", r.get("reason"), "quarantine", r.get("quarantine"))
    b.close()
