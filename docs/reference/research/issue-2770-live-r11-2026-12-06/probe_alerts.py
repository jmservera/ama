"""Live probe for #2770: alerts panel and cited lookup on one demo case. Usage: python3 probe_alerts.py LABEL CASE_ID

Sign-in values are read from the owner's home files at run time and never printed or stored.
"""
import json
import os
import re
import sys

from playwright.sync_api import sync_playwright

H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
label, case_id = sys.argv[1], sys.argv[2]
home = os.path.expanduser("~")
u = open(home + "/.ama-test-user-id").read().strip()
p = open(home + "/.ama-test-user").read().strip()


def login(page):
    page.goto(H + "/sign-in")
    for _ in range(4):
        try:
            if page.locator("input[name=loginfmt]").is_visible(timeout=3000):
                page.fill("input[name=loginfmt]", u)
                page.click("input[type=submit]")
                page.wait_for_timeout(1500)
            if page.locator("input[name=passwd]").is_visible(timeout=3000):
                page.fill("input[name=passwd]", p)
                page.click("input[type=submit]")
                page.wait_for_timeout(2000)
            if page.locator("#idBtn_Back").is_visible(timeout=2000):
                page.click("#idBtn_Back")
                page.wait_for_timeout(2000)
        except Exception:
            pass
    page.wait_for_timeout(6000)


res = {"label": label, "case": case_id}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={"width": 1440, "height": 900})
    pg = c.new_page()
    login(pg)
    pg.goto(H + "/app#/case/" + case_id)
    pg.wait_for_timeout(9000)
    for name in ("Blockers and safety",):
        tab = pg.get_by_role("tab", name=re.compile(name))
        if tab.count():
            for _ in range(4):
                tab.first.click()
                pg.wait_for_timeout(5000)
                if pg.locator("#case-panel-blockers").is_visible():
                    break
    panel = pg.locator("#regulatory-alerts")
    try:
        pg.wait_for_selector("#regulatory-alerts article.regulatory-alert", timeout=25000)
    except Exception:
        pass
    res["alerts_panel_present"] = panel.count() == 1
    if res["alerts_panel_present"]:
        t = re.sub(r"\s+", " ", panel.inner_text())
        res["alerts_status"] = re.findall(r"\d+ visible alerts\. Coverage: \w+", t)
        res["alert_cards"] = panel.locator("article.regulatory-alert").count()
        res["alert_statuses"] = re.findall(r"Status: ([a-z ]+?)(?: Plain-language| status)", t)[:6]
        res["ai_notice"] = "This explanation is AI generated." in t
        res["alerts_in_plain_words"] = "In plain words" in t
        res["alerts_checkbox"] = panel.locator("input[type=checkbox]").count()
        res["synthetic_label"] = "synthetic-demo" in t
        panel.scroll_into_view_if_needed()
        panel.screenshot(path=f"{OUT}/{label}-alerts-panel.png")
    chat = pg.locator("#regulatory-chat")
    res["lookup_visible_tab_url"] = re.sub(r"\?.*", "", pg.url)
    res["lookup_present"] = chat.count() == 1
    if res["lookup_present"]:
        chat.evaluate("e => { for (let n = e; n; n = n.parentElement) if (n.tagName === 'DETAILS') n.open = true; }")
        pg.wait_for_timeout(1500)
        t = re.sub(r"\s+", " ", chat.text_content())
        res["lookup_checkbox"] = chat.locator("input[type=checkbox]").count()
        res["lookup_plain_language_label"] = "Plain-language explanations" in t
        res["lookup_in_plain_words"] = "In plain words" in t
        res["lookup_dpo_notice"] = "DPO" in t
        try:
            chat.screenshot(path=f"{OUT}/{label}-lookup-panel.png", timeout=5000)
        except Exception:
            res["lookup_screenshot"] = "hidden in closed chat drawer"
    b.close()
print(json.dumps(res, indent=1))
json.dump(res, open(f"{OUT}/{label}.json", "w"), indent=1)
