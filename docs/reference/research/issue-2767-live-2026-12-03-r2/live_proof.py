"""Live proof for #2767 (pass 2): seeded documents and automatic async analysis on the demo app.

Credentials are read at runtime and never printed. Only counts, statuses and screenshots are recorded.
"""
import json, os, time
from playwright.sync_api import sync_playwright

H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
u = open(home + "/.ama-test-user-id").read().strip()
p = open(home + "/.ama-test-user").read().strip()


def login(page):
    page.goto(H + "/sign-in")
    for _ in range(4):
        try:
            if page.locator("input[name=loginfmt]").is_visible(timeout=3000):
                page.fill("input[name=loginfmt]", u); page.click("input[type=submit]"); page.wait_for_timeout(1500)
            if page.locator("input[name=passwd]").is_visible(timeout=3000):
                page.fill("input[name=passwd]", p); page.click("input[type=submit]"); page.wait_for_timeout(2000)
            if page.locator("#idBtn_Back").is_visible(timeout=2000):
                page.click("#idBtn_Back"); page.wait_for_timeout(2000)
        except Exception:
            pass
    page.wait_for_load_state("load"); page.wait_for_timeout(5000)


res = {"checks": []}


def check(name, ok, detail=""):
    res["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
    print("PASS" if ok else "FAIL", name, detail)


def gap_text(pg, cid):
    pg.goto(f"{H}/app#/case/{cid}")
    pg.get_by_role("tab", name="Survey and assessment", exact=True).click()
    pg.get_by_role("heading", name="Documents", exact=True).wait_for(timeout=60000)
    pg.get_by_role("button", name="Check Documents for Gaps", exact=True).click()
    pg.locator("[data-gap-check] li").first.wait_for(timeout=120000)
    return pg.locator("[data-gap-check]").inner_text()


with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={"width": 1440, "height": 1000})
    pg = c.new_page()
    login(pg)
    items = c.request.get(H + "/api/cases", timeout=120000).json()
    items = items.get("items", items) if isinstance(items, dict) else items
    ids = [i["id"] for i in items[:5]]
    res["sampled"] = len(ids)
    texts = {}
    for i, cid in enumerate(ids):
        t = gap_text(pg, cid)
        texts[cid] = {"present": t.count("likely present"), "missing": t.count("likely missing"),
                      "no_model_answer": "no model answer" in t}
        pg.wait_for_timeout(20000)
        if i == 0:
            pg.screenshot(path=f"{OUT}/screens/01-live-seeded-case-gap-check.png")
    res["gap_results"] = texts
    answered = {k: v for k, v in texts.items() if not v["no_model_answer"]}
    check("at least one seeded case read by the live model shows a deliberate gap",
          any(v["missing"] > 0 for v in answered.values()), json.dumps(texts))
    gap_id = next((k for k, v in texts.items() if v["missing"] > 0), None)
    if gap_id:
        gap_text(pg, gap_id)
        pg.screenshot(path=f"{OUT}/screens/02-live-gap-case.png")
    cid = ids[0]
    pg.goto(f"{H}/app#/case/{cid}")
    pg.get_by_role("tab", name="Survey and assessment", exact=True).click()
    pg.get_by_role("heading", name="Documents", exact=True).wait_for(timeout=60000)
    pg.get_by_label("Type of document", exact=True).select_option("Design")
    pg.get_by_label("Choose a file", exact=True).set_input_files({
        "name": "live-proof-design-2.txt", "mimeType": "text/plain",
        "buffer": b"Synthetic retrofit design and specification. Measures schedule: 1 loft insulation."})
    pg.locator("#doc-upload-source").fill("Synthetic live proof")
    pg.locator("#doc-upload-source_version").fill("1")
    pg.locator("#doc-upload-reason").fill("Issue 2767 live proof")
    t0 = time.monotonic()
    pg.get_by_role("button", name="Add document", exact=True).click()
    pg.get_by_role("link", name="live-proof-design-2.txt", exact=True).wait_for(timeout=60000)
    returned = time.monotonic() - t0
    region = pg.locator("[data-doc-analysis]")
    seen = []
    try:
        region.locator("[data-analysis-state]").first.wait_for(timeout=10000)
        seen.append(region.locator("[data-analysis-state]").first.get_attribute("data-analysis-state"))
    except Exception:
        pass
    pg.screenshot(path=f"{OUT}/screens/03-live-checking.png")
    check("region is polite live status", region.get_attribute("role") == "status" and region.get_attribute("aria-live") == "polite")
    done = False
    t1 = time.monotonic()
    while time.monotonic() - t1 < 420:
        pg.wait_for_timeout(5000)
        if region.locator("[data-analysis-state=done], [data-analysis-state=failed]").count():
            done = True
            break
    res["seconds_to_result"] = round(time.monotonic() - t1, 1)
    state = region.locator("[data-analysis-state]").first.get_attribute("data-analysis-state") if done else "timeout"
    txt = region.inner_text() if done else ""
    res.update(upload_returned_s=round(returned, 2), first_state=seen, final_state=state,
               final_text_has_summary="Summary" in txt, final_text_present=txt.count("likely present"), final_text_missing=txt.count("likely missing"))
    pg.screenshot(path=f"{OUT}/screens/04-live-analysis-result.png")
    check("upload returns before analysis completes", bool(seen) and seen[0] in ("queued", "running"), f"{returned:.2f}s, first state {seen}")
    check("result appears automatically without a click", state == "done" and "Summary" in txt, state)
    b.close()
json.dump(res, open(f"{OUT}/live-proof-result.json", "w"), indent=2)
print(all(x["ok"] for x in res["checks"]))
