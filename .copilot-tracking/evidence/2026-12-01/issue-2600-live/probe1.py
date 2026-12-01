import json, sys
from playwright.sync_api import sync_playwright
from common import *
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context().new_page(); login(pg)
    s, me = call(pg, "GET", "/api/me"); print("me", s, me.get("role") if isinstance(me, dict) else me)
    s, a = call(pg, "GET", "/api/assistants"); print("assistants", s)
    json.dump(a, open(OUT + "/assistants-before.json", "w"), indent=1)
    if isinstance(a, dict):
        print(list(a.keys()))
    b.close()
