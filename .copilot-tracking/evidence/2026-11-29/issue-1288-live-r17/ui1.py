"""Employee case screenshots, issue 1288 r17. Credentials read at runtime, never printed."""
import json, os, re, time
exec(open("walk2.py").read().split("import time, datetime")[0])
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1366, "height": 1200}); pg = c.new_page()
    pg.goto(APP + "/api/me", wait_until="commit", timeout=90000); login(pg)
    pg.goto(APP + "/", wait_until="networkidle"); pg.wait_for_timeout(3000)
    out["landing"] = EMAIL.sub("[email]", pg.inner_text("body"))[:200]
    for sel in ("text=Sign in to the workbench", "a:has-text('Sign in')", "button:has-text('Sign in')"):
        el = pg.query_selector(sel)
        if el:
            el.click(); pg.wait_for_timeout(8000); out["clicked"] = sel; break
    pg.wait_for_selector("text=Signed in", timeout=30000); pg.click("text=Signed in")
    pg.wait_for_url(re.compile("^" + re.escape(APP)), timeout=60000); pg.wait_for_timeout(6000)
    out["url_after"] = pg.url
    pg.goto(APP + "/app#/case/ZF-2025-0030"); pg.wait_for_timeout(12000)
    out["url_case"] = pg.url
    tabs = pg.query_selector_all("[role=tab]")
    out["tabs"] = [EMAIL.sub("[email]", t.inner_text())[:40] for t in tabs][:25]
    for i, t in enumerate(tabs):
        name = out["tabs"][i] if i < len(out["tabs"]) else ""
        if not re.search(r"sensor|quality|assist|AI|evidence", name, re.I):
            continue
        t.click(); pg.wait_for_timeout(5000)
        panel = pg.query_selector("[role=tabpanel]:not([hidden])")
        if panel:
            raw = panel.inner_text(); key = re.sub(r"\W+", "_", name.lower())[:24]
            out["panel_" + key] = EMAIL.sub("[email]", re.sub(r"\s+", " ", raw))[:3500]
            if not EMAIL.search(raw): panel.screenshot(path=f"ui_{key}.png")
    out["body"] = EMAIL.sub("[email]", re.sub(r"\s+", " ", pg.inner_text("body")))[:500]
    json.dump(out, open("ui_r17.json", "w"), indent=1)
    print(json.dumps(out, indent=1)[:4500])
    b.close()
