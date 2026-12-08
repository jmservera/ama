"""Live re-proof for issue 2771 on the current demo revision: Draft with AI, edit, Send Email deeplink (never sent).

Runs the flow on ZF-2025-0031 and on the first case that records a resident email, so the `to` key is
exercised. Credentials are read at runtime and never printed or saved. Writes redacted JSON and
screenshots next to this file. The resident address itself is never recorded, only its domain class.
"""

import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
APP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
HEADINGS = (
    "What we need to do",
    "What you may need to give us",
    "What the contractor or reviewer will need ready",
)


def first_token(path: Path) -> str:
    raw = path.read_text().strip()
    try:
        raw = next(v for v in json.loads(raw).values() if isinstance(v, str))
    except (ValueError, StopIteration, AttributeError):
        pass
    return raw


username = first_token(Path.home() / ".ama-test-user-id")
password = first_token(Path.home() / ".ama-test-user")
record = {"app": APP, "synthetic_demo": True, "cases": {}}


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


def run_case(ctx, page, case, shot):
    out = {}
    meta = {}

    def on_response(r):
        if r.url.endswith(f"/api/cases/{case}/ai") and r.request.method == "POST":
            j = r.json()
            meta.update({k: j.get(k) for k in ("label", "source", "model", "status", "validated", "enabled", "envelope", "instruction_status") if k in j})

    page.on("response", on_response)
    page.evaluate("window.__opens = []")
    page.goto(APP + "/app#/case/" + case)
    page.reload()
    page.wait_for_timeout(8000)
    try:
        page.get_by_role("tab", name="Resident", exact=False).click(timeout=120000)
    except Exception:
        page.screenshot(path=str(OUT / "debug.png"))
        print(page.url, page.locator("[role=tab]").all_inner_texts(), page.locator("h1,h2").all_inner_texts()[:5])
        raise
    page.get_by_role("button", name="Draft with AI", exact=True).click(timeout=20000)
    page.wait_for_selector("textarea[name=resident-ai-draft]", timeout=120000)
    page.wait_for_timeout(1500)
    area = page.locator("textarea[name=resident-ai-draft]")
    text = area.input_value()
    out["ai_response_meta"] = meta
    out["draft_length"] = len(text)
    out["draft_headings"] = {h: h in text for h in HEADINGS}
    out["draft_text"] = text
    page.screenshot(path=str(OUT / f"{shot}-draft.png"), full_page=True)
    edit = "\n\nEdited by officer: please confirm a time that suits you & your household?"
    area.fill(text + edit)
    out["edit_kept"] = edit in area.input_value()
    sent = []
    def on_request(r):
        if r.method != "GET":
            sent.append((r.method, urlparse(r.url).path))

    page.on("request", on_request)
    btn = page.get_by_role("button", name="Send Email", exact=True)
    out["send_email_button_count"] = btn.count()
    with ctx.expect_page(timeout=20000) as popup_info:
        btn.click()
    popup = popup_info.value
    popup.wait_for_timeout(2000)
    opens = page.evaluate("window.__opens")
    out["window_open_calls"] = len(opens)
    out["window_open_target_features"] = opens[0][1:] if opens else None
    called = urlparse(opens[0][0]) if opens else urlparse("")
    cq = parse_qs(called.query)
    out["deeplink_host_path"] = called.netloc + called.path
    out["deeplink_query_keys"] = list(cq)
    out["deeplink_to_present"] = bool(cq.get("to", [""])[0])
    out["deeplink_to_domain"] = cq.get("to", [""])[0].split("@")[-1]
    out["deeplink_subject"] = cq.get("subject", [""])[0]
    out["deeplink_body_has_edit"] = edit in cq.get("body", [""])[0]
    out["deeplink_body_has_three_headings"] = all(h in cq.get("body", [""])[0] for h in HEADINGS)
    out["deeplink_raw_has_encoded_ampersand"] = "%26" in called.query
    out["deeplink_to_raw_has_at_encoded"] = "to=" in called.query and "%40" in called.query.split("to=")[1].split("&")[0] if out["deeplink_to_present"] else None
    popup.close()
    page.wait_for_timeout(500)
    page.remove_listener("request", on_request)
    out["page_post_requests_after_click"] = sent
    out["status_line"] = page.locator("[aria-live]").all_inner_texts()
    page.screenshot(path=str(OUT / f"{shot}-after-send-email.png"), full_page=True)
    page.remove_listener("response", on_response)
    return out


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
        listing = page.evaluate("fetch('/api/cases').then(r => r.json())")
        rows = listing if isinstance(listing, list) else next((v for v in listing.values() if isinstance(v, list)), [])
        record["listing_shape"] = type(listing).__name__ + ":" + ",".join(sorted(listing)) if isinstance(listing, dict) else "list"
        ids = [c["id"] for c in rows if isinstance(c, dict) and "id" in c]
        record["case_count"] = len(ids)
        with_email = page.evaluate(
            """async (ids) => { const out = []; for (const id of ids) {
              const r = await fetch('/api/cases/' + id); if (!r.ok) continue;
              const j = await r.json(); const c = j.case || j;
              if (c.resident && c.resident.email) out.push(id); if (out.length >= 3) break; } return out; }""",
            ids,
        )
        record["cases_with_resident_email"] = with_email
        targets = ["ZF-2025-0031"] + with_email[:1]
        record["targets"] = targets
        for i, case in enumerate(targets):
            record["cases"][case] = run_case(ctx, page, case, f"{i + 1:02d}-{case}")
    browser.close()
blob = json.dumps(record, indent=2)
assert password not in blob and username not in blob
(OUT / "live-reproof.json").write_text(blob + "\n")
print(json.dumps({k: ({c: {kk: vv for kk, vv in v.items() if kk != "draft_text"} for c, v in val.items()} if k == "cases" else val) for k, val in record.items()}, indent=2))
