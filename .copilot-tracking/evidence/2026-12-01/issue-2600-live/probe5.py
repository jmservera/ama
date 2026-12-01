from playwright.sync_api import sync_playwright
from common import *
CID="ZF-2025-0031"; DOC="d78aded7c24a"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context().new_page(); login(pg)
    s, r = call(pg, "POST", f"/api/cases/{CID}/funding-draft", {}); a = r["ai"]
    print("funding_draft", s, a["source"], a["model"], a["validated"], a.get("usage"), a.get("reason"))
    s, r = call(pg, "POST", f"/api/cases/{CID}/read-doc", {"id": DOC, "ai_derivative": "synthetic_safe"})
    print("read_document", s, r["source"], r["model"], r["validated"], r.get("usage"), "text_len", len(r.get("text","")))
    s, r = call(pg, "GET", "/api/briefing")
    print("briefing", s, r["source"], r.get("reason"))
    b.close()
