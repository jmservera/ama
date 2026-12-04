"""Live Check Documents for Gaps on ZF-2025-0031 (issue 2781), staff app, Playwright.

The button is read-only on the case ("The case and its documents are unchanged"). Credentials are
read at runtime and never printed or saved.
"""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "evidence"
APP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
CASE = "ZF-2025-0031"
user = (Path.home() / ".ama-test-user-id").read_text().strip()
secret = (Path.home() / ".ama-test-user").read_text().strip()
rec = {"case": CASE, "methods": []}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
    page.on("request", lambda r: rec["methods"].append(r.method) if "/api/" in r.url else None)
    page.goto(APP + "/app", wait_until="domcontentloaded", timeout=60000)
    for _ in range(10):
        if page.url.startswith(APP):
            break
        page.wait_for_timeout(2000)
        if page.locator('input[type="email"]:visible').count():
            page.locator('input[type="email"]:visible').first.fill(user)
        if page.locator('input[type="password"]:visible').count():
            page.locator('input[type="password"]:visible').first.fill(secret)
        sub = page.locator('input[type="submit"]:visible, button[type="submit"]:visible')
        if sub.count():
            sub.first.click()
        page.wait_for_timeout(3000)
    rec["authenticated"] = page.url.startswith(APP)
    page.goto(f"{APP}/app#/case/{CASE}?tab=survey", wait_until="domcontentloaded")
    page.wait_for_timeout(8000)
    btn = page.get_by_role("button", name="Check Documents for Gaps")
    if not btn.count():
        for name in ("Documents", "Survey"):
            tab = page.get_by_role("tab", name=name)
            if tab.count():
                tab.first.click()
                page.wait_for_timeout(1500)
                if btn.count():
                    break
    rec["button_found"] = btn.count() > 0
    if btn.count():
        before = len(rec["methods"])
        btn.first.click()
        page.wait_for_function(
            "() => /Model calls: \\d|Use the checklist above and read/.test(document.body.innerText)",
            timeout=150000,
        )
        text = page.locator("main").inner_text()
        i = text.find("Source: Microsoft Decision") if "Source: Microsoft Decision" in text else max(text.find("Source: no model answer"), 0)
        rec["result_text"] = text[i : i + 1200]
        rec["requests_after_click"] = rec["methods"][before:]
        page.screenshot(path=str(OUT / "gap-check-0031.png"))
    out = json.dumps(rec, indent=1)
    assert user not in out and secret not in out
    (OUT / "gap-check-0031.json").write_text(out)
    print(out[:3000])
    b.close()
