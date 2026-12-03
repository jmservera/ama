"""Local rendered proof of the briefing items UI with a shaped AI payload (synthetic loopback only)."""

import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from checks.design_system_browser_check import check, main
from checks.workbench_browser_check import MANIFEST, synthetic_data
from zava_forward.core import ai_tasks

OUT = Path(sys.argv[1])


def run_browser(base: str) -> None:
    role = next(r for r in MANIFEST["roles"] if r["role"] in ("Programme Manager", "Programme Support Officer"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(viewport={"width": 1280, "height": 1100}).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(base + "/app")
        page.locator("#email").fill(role["email"])
        page.locator("#pw").fill("synthetic-check")
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.get_by_role("heading", name="My cases today", exact=True).wait_for()
        real = {"scope": "programme", "source": "ai", "scope_label": "All programme cases", "case_count": 443, "summary_count": 2, "date": "2026-12-02"}
        ids = ["ZF-1", "ZF-2"]
        facts = [dict(id=ids[0], address="1 Example Road", stage="Survey booked", days=40, open_safety=1),
                 dict(id=ids[1], address="2 Example Road", stage="Design", days=12, open_safety=0)]
        raw = [
            dict(text="Good morning.", citations=[], unresolved=[]),
            dict(text="1 Example Road is at Survey booked for 40 days, with a safety issue,.", citations=[], unresolved=[ids[0]]),
            dict(text="2 Example Road is at Design for 99 days.", citations=[f"{ids[1]}: Stage: Design"], unresolved=[]),
        ]
        items, dropped = ai_tasks.briefing_items(raw, facts)
        payload = dict(real, source="ai", statements=items, text=" ".join(i["text"] for i in items), verified=False)
        page.route("**/api/briefing**", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(payload)))
        page.get_by_role("button", name=re.compile("Refresh briefing|Try loading briefing again")).click()
        section = page.locator("section.ai").filter(has=page.get_by_role("heading", name="Today's briefing", exact=True))
        section.locator("ol.briefing-statements > li").first.wait_for()
        for d in section.locator("ol.briefing-statements details").all():
            d.locator("summary").click()
        text = section.inner_text()
        check("no greeting item", "Good morning" not in text)
        check("two items", section.locator("ol.briefing-statements > li").count() == 2)
        links = section.locator("[data-statement-cases] a")
        check("each item has an open-case link", links.count() == 2 and all(
            (links.nth(i).get_attribute("href") or "").startswith("#/case/") for i in range(2)))
        check("matched sources labelled", section.locator("[data-matched-sources]").count() >= 1)
        check("cited source shown", f"{ids[1]}: Stage: Design" in text)
        check("mismatch flagged", "99 days" in text and "Do not rely on this statement" in text)
        section.screenshot(path=str(OUT / "after-render-items.png"))
        empty = dict(payload, statements=[], text="")
        page.unroute("**/api/briefing**")
        page.route("**/api/briefing**", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(empty)))
        page.get_by_role("button", name=re.compile("Refresh briefing|Try loading briefing again")).click()
        section.locator("[data-briefing-empty]").wait_for()
        check("empty state message", section.locator("ol.briefing-statements").count() == 0)
        check("no js errors", not errors)
        browser.close()


if __name__ == "__main__":
    sys.argv = sys.argv[:1]
    main(run_browser, synthetic_data)
