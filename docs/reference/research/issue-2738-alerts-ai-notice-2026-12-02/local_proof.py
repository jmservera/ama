"""Local proof of the Regulatory alerts panel after issue 2738, using the synthetic test fixture.
Run from the repo root: python3 local_proof.py OUT_DIR. Prints JSON, no credentials."""

import json
import sys
from datetime import timedelta
from pathlib import Path

root = Path(__file__).resolve().parents[4]
for p in ("src/core/tests", "src/core/src", "src/agents/src", "src/api/src", "src/api/tests"):
    sys.path.insert(0, str(root / p))
from playwright.sync_api import sync_playwright
from regulatory_fixture import NOW
from test_regulatory_chat_api import RegulatoryApi

out = Path(sys.argv[1])
fx = RegulatoryApi("runTest")
fx.setUp()
try:
    fx.f.source(
        version=2, text="Synthetic hazard reports go to a human reviewer; this fixture is not law."
    )
    fx.f.card(pid="synthetic@v2#0001")
    fx.app.rule_engine().run(fx.f.store, "ZF-1", "schedule", now=NOW + timedelta(days=1))
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        c = b.new_context(viewport={"width": 1440, "height": 900})
        c.add_cookies(
            [
                {
                    "name": "zf_session",
                    "value": fx.cookies["sam@example.test"].split("=", 1)[1],
                    "url": fx.base,
                }
            ]
        )
        pg = c.new_page()
        pg.goto(fx.base + "/app#/case/ZF-1?tab=blockers")
        pg.reload()
        pg.wait_for_selector("#regulatory-alerts .regulatory-alert", timeout=20000)
        panel = pg.locator("#regulatory-alerts")
        text = panel.inner_text()
        res = {
            "checkbox_count": panel.locator("input[type=checkbox]").count(),
            "plain_toggle_text": "Plain-language explanations" in text,
            "in_plain_words_count": text.count("In plain words:"),
            "guidance_block_count": panel.locator(".regulatory-guidance").count(),
            "dpo_note_present": "DPO" in text,
            "ai_notice_count": panel.get_by_text(
                "This explanation is AI generated.", exact=True
            ).count(),
            "ai_notice_visible": panel.locator(".regulatory-ai-notice").is_visible(),
            "visible_explanations": panel.locator(".plain-explanation:visible").count(),
            "alert_count": panel.locator(".regulatory-alert").count(),
            "coverage_explanation": panel.locator(".regulatory-coverage-explanation").inner_text(),
        }
        pg.evaluate("document.querySelector('#regulatory-alerts').scrollIntoView()")
        pg.screenshot(path=str(out / "local-after-alerts-panel.png"))
        # Empty state: every alert request returns no alerts.
        pg.route(
            "**/api/law/alerts*",
            lambda r: r.fulfill(
                status=200,
                content_type="application/json",
                body=json.dumps({"homes": [], "coverage_status": "unknown"}),
            ),
        )
        pg.get_by_role("button", name="Refresh alerts", exact=True).click()
        panel.get_by_text("0 visible alerts").wait_for()
        res["empty_state_explanation"] = panel.locator(
            ".regulatory-coverage-explanation"
        ).inner_text()
        res["empty_state_explanation_visible"] = panel.locator(
            ".regulatory-coverage-explanation"
        ).is_visible()
        pg.evaluate("document.querySelector('#regulatory-alerts').scrollIntoView()")
        pg.screenshot(path=str(out / "local-after-alerts-empty.png"))
        b.close()
    print(json.dumps(res, indent=1))
finally:
    fx.doCleanups()
