"""Probe the Regulatory alerts panel and print a JSON summary; prints no credentials.
Usage: probe_alerts.py BASE_URL SHOT_PATH [STORAGE_STATE_JSON]  (case id via CASE env, default ZF-2025-0122)"""

import json
import os
import sys

from playwright.sync_api import sync_playwright

base, shot = sys.argv[1], sys.argv[2]
state = sys.argv[3] if len(sys.argv) > 3 else None
case = os.environ.get("CASE", "ZF-2025-0122")
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(viewport={"width": 1440, "height": 900}, storage_state=state)
    pg = c.new_page()
    pg.goto(f"{base}/app#/case/{case}")
    pg.wait_for_load_state("networkidle")
    pg.wait_for_selector("#regulatory-alerts", timeout=30000)
    pg.wait_for_timeout(3000)
    panel = pg.locator("#regulatory-alerts")
    text = panel.inner_text()
    out = {
        "checkbox_count": panel.locator("input[type=checkbox]").count(),
        "plain_toggle_label": panel.get_by_text("Plain-language explanations", exact=False).count(),
        "in_plain_words_count": text.count("In plain words:"),
        "guidance_block_count": panel.locator(".regulatory-guidance").count(),
        "dpo_note_present": "DPO" in text,
        "ai_notice_count": panel.get_by_text(
            "This explanation is AI generated.", exact=True
        ).count(),
        "visible_explanations": panel.locator(".plain-explanation:visible").count(),
        "alert_count": panel.locator(".regulatory-alert").count(),
        "text_sample": text[:700],
    }
    panel.scroll_into_view_if_needed()
    panel.screenshot(path=shot)
    print(json.dumps(out, indent=1))
