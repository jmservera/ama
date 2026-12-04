"""Live check for issue 2771 on revision 0000331: Draft with AI, edit, Send Email deeplink (never sent).

Credentials are read at runtime and never printed or saved. Writes redacted JSON and screenshots next to this file.
"""

import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
APP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
CASE = "ZF-2025-0031"


def first_token(path: Path) -> str:
    raw = path.read_text().strip()
    try:
        raw = next(v for v in json.loads(raw).values() if isinstance(v, str))
    except (ValueError, StopIteration, AttributeError):
        pass
    return raw


username = first_token(Path.home() / ".ama-test-user-id")
password = first_token(Path.home() / ".ama-test-user")
record = {"app": APP, "case": CASE, "synthetic_demo": True}


def authenticate(page) -> bool:
    page.goto(APP + "/app", wait_until="domcontentloaded", timeout=60000)
    for _ in range(10):
        if page.url.startswith(APP):
            return True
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
    return False


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_init_script(
        "const o = window.open; window.__opens = []; "
        "window.open = function (...a) { window.__opens.push(a); return o.apply(this, a); };"
    )
    page = ctx.new_page()
    record["authenticated"] = authenticate(page)
    if record["authenticated"]:
        record["role"] = page.evaluate("fetch('/api/me').then(r => r.json()).then(j => j.user && j.user.role)")
        meta = {}

        def on_response(r):
            if r.url.endswith(f"/api/cases/{CASE}/ai") and r.request.method == "POST":
                j = r.json()
                meta.update({k: j.get(k) for k in ("label", "source", "model", "status", "validated", "enabled", "envelope", "instruction_status") if k in j})
                meta["response_keys"] = sorted(j)

        page.on("response", on_response)
        page.goto(APP + f"/app#/case/{CASE}")
        page.get_by_role("tab", name="Resident", exact=False).click(timeout=20000)
        page.get_by_role("button", name="Draft with AI", exact=True).click(timeout=20000)
        page.wait_for_selector("textarea[name=resident-ai-draft]", timeout=90000)
        page.wait_for_timeout(1500)
        area = page.locator("textarea[name=resident-ai-draft]")
        text = area.input_value()
        record["ai_response_meta"] = meta
        record["draft_length"] = len(text)
        record["draft_headings"] = {
            h: h in text
            for h in (
                "What we need to do",
                "What you may need to give us",
                "What the contractor or reviewer will need ready",
            )
        }
        record["draft_text"] = text
        page.screenshot(path=str(OUT / "01-draft-with-ai.png"), full_page=True)
        edit = "\n\nEdited by officer: please confirm a time that suits you & your household?"
        area.fill(text + edit)
        record["edit_kept"] = edit in area.input_value()
        sent = []
        page.on("request", lambda r: sent.append((r.method, urlparse(r.url).path)) if r.method != "GET" else None)
        btn = page.get_by_role("button", name="Send Email", exact=True)
        record["send_email_button_count"] = btn.count()
        with ctx.expect_page(timeout=20000) as popup_info:
            btn.click()
        popup = popup_info.value
        popup.wait_for_timeout(2000)
        url = popup.url
        parsed = urlparse(url)
        q = parse_qs(parsed.query)
        record["popup_final_host_path"] = parsed.netloc + parsed.path
        record["popup_url_is_outlook"] = "outlook" in parsed.netloc
        opens = page.evaluate("window.__opens")
        record["window_open_calls"] = len(opens)
        record["window_open_target_features"] = opens[0][1:] if opens else None
        called = urlparse(opens[0][0]) if opens else parsed
        cq = parse_qs(called.query)
        record["deeplink_host_path"] = called.netloc + called.path
        record["deeplink_query_keys"] = list(cq)
        record["deeplink_to_domain"] = cq.get("to", [""])[0].split("@")[-1]
        record["deeplink_subject"] = cq.get("subject", [""])[0]
        record["deeplink_body_has_edit"] = edit in cq.get("body", [""])[0]
        record["deeplink_body_has_three_headings"] = all(h in cq.get("body", [""])[0] for h in record["draft_headings"])
        record["deeplink_raw_has_encoded_ampersand"] = "%26" in called.query
        popup.close()
        page.wait_for_timeout(500)
        record["page_post_requests_after_click"] = sent
        record["status_line"] = page.locator("[aria-live]").all_inner_texts()
        page.screenshot(path=str(OUT / "02-after-send-email-click.png"), full_page=True)
    browser.close()
blob = json.dumps(record, indent=2)
assert password not in blob and username not in blob
(OUT / "live-verify.json").write_text(blob + "\n")
print(json.dumps({k: v for k, v in record.items() if k != "draft_text"}, indent=2))
