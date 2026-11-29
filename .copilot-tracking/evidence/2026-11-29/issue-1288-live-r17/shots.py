"""Employee case screenshots for home ZF-2025-0030 (issue 1288, r16). Credentials read at runtime, never printed; a screenshot is kept only when its panel text has no e-mail address."""
import json, os, re, sys, time
exec(open("live_probe.py").read().split("res = {}")[0])
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1366, "height": 1100}); pg = c.new_page()
    pg.goto(APP + "/api/me", wait_until="commit", timeout=90000); login(pg)
    pg.goto(APP + "/#/case/ZF-2025-0030", wait_until="networkidle"); pg.wait_for_timeout(4000)
    link = pg.query_selector("text=Sign in to the workbench")
    if link:
        link.click(); pg.wait_for_timeout(6000)
        pg.goto(APP + "/#/case/ZF-2025-0030"); pg.wait_for_timeout(8000)
    out["url"] = pg.url
    out["tabs"] = [EMAIL.sub("[email]", t.inner_text())[:40] for t in pg.query_selector_all("[role=tab]")][:20]
    for label, sel in (("sensors", "#sensors"), ("assistant", "#assistants, [data-panel=assistants], section[aria-label*=ssistant]")):
        el = pg.query_selector(sel)
        if el:
            el.scroll_into_view_if_needed(); pg.wait_for_timeout(1000)
            raw = el.inner_text(); out[label] = EMAIL.sub("[email]", re.sub(r"\s+", " ", raw))[:2500]
            if not EMAIL.search(raw): el.screenshot(path=f"ui_{label}.png")
        else:
            out[label] = None
    out["body"] = EMAIL.sub("[email]", re.sub(r"\s+", " ", pg.inner_text("body")))[:400]
    json.dump(out, open("ui.json", "w"), indent=1)
    print(json.dumps(out)[:3500])
    b.close()
