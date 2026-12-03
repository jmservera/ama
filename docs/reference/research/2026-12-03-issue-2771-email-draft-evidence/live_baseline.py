"""Live demo read-only check for issue 2771: what the deployed build shows on the Resident tab.

Reuses the authenticate helper of the 2026-10-30 acceptance script; credentials are read inside that helper at
runtime and never printed. Writes a redacted JSON and a screenshot next to this file.
"""

import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
APP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"


def first_token(path: Path) -> str:
    raw = path.read_text().strip()
    try:
        data = json.loads(raw)
        raw = next(v for v in data.values() if isinstance(v, str))
    except (ValueError, StopIteration, AttributeError):
        pass
    return raw


username = first_token(Path.home() / ".ama-test-user-id")
password = first_token(Path.home() / ".ama-test-user")
record = {"app": APP, "synthetic_demo": True}


def authenticate(page) -> str:
    page.goto(APP + "/app", wait_until="domcontentloaded", timeout=60000)
    for _ in range(10):
        if page.url.startswith(APP):
            return "authenticated_callback"
        page.wait_for_timeout(2000)
        email = page.locator('input[type="email"]:visible')
        secret = page.locator('input[type="password"]:visible')
        if email.count():
            email.first.fill(username)
        if secret.count():
            secret.first.fill(password)
        submit = page.locator('input[type="submit"]:visible, button[type="submit"]:visible')
        if submit.count():
            submit.first.click()
        page.wait_for_timeout(3000)
    return "authentication_not_completed"


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    record["outcome"] = authenticate(page)
    if record["outcome"] == "authenticated_callback":
        me = page.evaluate("fetch('/api/me').then(r => r.json()).then(j => ({role: j.user && j.user.role}))")
        record["role"] = me.get("role")
        cases = page.evaluate("fetch('/api/cases?view=all&limit=8').then(r => r.json())")
        record["list_keys"] = sorted(cases) if isinstance(cases, dict) else "list"
        items = cases if isinstance(cases, list) else next((v for v in cases.values() if isinstance(v, list) and v and isinstance(v[0], dict) and "id" in v[0]), [])
        record["case_count"] = len(items)
        for item in items[:5]:
            cid = item["id"]
            page.goto(APP + f"/app#/case/{cid}")
            try:
                page.get_by_role("tab", name="Resident", exact=False).click(timeout=15000)
                page.get_by_role("button", name="Draft with AI", exact=True).click(timeout=15000)
                page.wait_for_selector("textarea[name=resident-ai-draft]", timeout=60000)
            except Exception as error:
                record.setdefault("attempts", []).append({"case": cid, "error": type(error).__name__})
                continue
            text = page.locator("textarea[name=resident-ai-draft]").input_value()
            record.update(
                case=cid,
                draft_has_three_parts=all(
                    h in text for h in ("What we need to do", "What you may need to give us", "What the contractor or reviewer will need ready")),
                send_email_button_count=page.get_by_role("button", name="Send Email", exact=True).count(),
                draft_first_200_chars=text[:200],
                draft_length=len(text),
            )
            page.screenshot(path=str(OUT / "live-baseline-resident-tab.png"), full_page=True)
            break
    browser.close()
blob = json.dumps(record, indent=2)
assert password not in blob and username not in blob
(OUT / "live-baseline.json").write_text(blob + "\n")
print(blob)
