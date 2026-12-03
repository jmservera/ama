"""Live My Cases briefing capture: briefing API JSON and a screenshot. Reads the credential at runtime only."""

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location(
    "ea", ROOT / ".copilot-tracking/changes/2026-10-30/employee-password-acceptance/employee_acceptance.py"
)
ea = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ea)
from playwright.sync_api import sync_playwright  # noqa: E402

ea.USERNAME = Path.home().joinpath(".ama-test-user-id").read_text().strip()


def login(page, password):
    page.goto(ea.APP + "/app", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector('input[type="email"]', timeout=30000)
    page.locator('input[type="email"]:visible').fill(ea.USERNAME)
    page.locator('input[type="submit"]:visible').press("Enter")
    page.wait_for_selector('input[type="password"]:visible', timeout=30000)
    page.wait_for_timeout(4000)
    page.locator('input[type="password"]:visible').fill(password)
    page.locator('input[type="submit"]:visible').press("Enter")
    for _ in range(20):
        page.wait_for_timeout(1500)
        if ea.allowed_origin(page.url, app=True):
            return "authenticated_callback"
        no = page.locator("#idBtn_Back")
        if no.count() and no.is_visible() and "Stay signed in" in page.locator("body").inner_text():
            no.click(no_wait_after=True)
    print(page.url.split("?")[0], ea.sanitize(page.locator("body").inner_text()[:300], password))
    return "login_not_completed"


tag = sys.argv[1] if len(sys.argv) > 1 else "before"
password = ea.parse_password(Path.home().joinpath(".ama-test-user").read_text())
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_context(viewport={"width": 1280, "height": 1000}).new_page()
    outcome = login(page, password)
    print("auth:", outcome)
    if outcome == "authenticated_callback":
        for mode in ("", "?mode=workflow"):
            data = page.evaluate(
                "async (m) => { const r = await fetch('/api/briefing' + m); return {status: r.status, body: await r.json()}; }",
                mode,
            )
            name = "workflow" if mode else "default"
            (HERE / f"{tag}-briefing-{name}.json").write_text(json.dumps(data, indent=2))
        ids = json.loads((HERE / f"{tag}-briefing-default.json").read_text())["body"]["source_case_ids"]
        cases = page.evaluate(
            """async (ids) => { const out = {}; for (const id of ids) { const r = await fetch('/api/cases/' + id);
            const c = r.ok ? await r.json() : {}; const d = c.case || c;
            out[id] = {status: r.status, stage: d.stage, days: d.days_in_stage, owner: d.owner,
              waiting_on: d.waiting_on, reason: d.reason, closed: d.closed,
              resident: d.resident && d.resident.name, address: d.home && d.home.address,
              open_hazards: (d.hazards || []).filter(h => !h.released).length}; } return out; }""",
            ids,
        )
        (HERE / f"{tag}-cases.json").write_text(json.dumps(cases, indent=2))
        page.goto(ea.APP + "/app#/", wait_until="domcontentloaded")
        page.wait_for_selector(".briefing .briefing-statements", timeout=90000)
        page.locator("section.briefing").screenshot(path=str(HERE / f"{tag}-briefing.png"))
    browser.close()
