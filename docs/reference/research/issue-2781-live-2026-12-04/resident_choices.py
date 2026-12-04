"""Read-only live check of the ZF-2025-0029 resident choices (issue 2781). No choice is changed.

Credentials come from ~/.ama-resident-test-user at runtime and are never printed or saved.
"""

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent
URL = "https://ca-resident-demo.happyriver-ace49996.uksouth.azurecontainerapps.io"
EMAIL, PASSWORD = (Path.home() / ".ama-resident-test-user").read_text().splitlines()[:2]
res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
    for _ in range(8):
        try:
            if page.request.get(URL + "/demo/session", timeout=60000).status == 200:
                break
        except Exception:
            time.sleep(5)
    page.goto(URL + "/", wait_until="networkidle", timeout=90000)
    page.fill("input[type=email], input[name=email], #email", EMAIL)
    page.fill("input[type=password]", PASSWORD)
    with page.expect_response(lambda x: x.url.endswith("/demo/login")) as ri:
        page.keyboard.press("Enter")
    res["login_status"] = ri.value.status
    page.wait_for_selector("#account:not([hidden])", timeout=90000)
    page.wait_for_selector("#sensor-consent", timeout=60000)
    page.wait_for_timeout(2000)
    res["home_text"] = page.locator("#account").inner_text()[:200].replace(EMAIL, "[account]")
    res["sensor_sharing_checked"] = page.locator("#sensor-consent").is_checked()
    res["sensor_status"] = page.locator("#sensor-consent-status").inner_text()
    summary = page.locator("#summary-ai-consent")
    res["ai_summary_checkbox_present"] = summary.count() == 1
    res["ai_summary_checked"] = summary.is_checked() if summary.count() else None
    page.locator("#sensor-consent").scroll_into_view_if_needed()
    page.screenshot(path=str(OUT / "evidence/resident-choices-0029.png"))
    out = json.dumps(res, indent=1)
    assert EMAIL not in out and PASSWORD not in out
    (OUT / "evidence/resident-choices-0029.json").write_text(out)
    print(out)
    b.close()
