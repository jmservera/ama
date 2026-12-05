"""Issue 2769 live probe: words and screenshot per case tab on the demo. Credentials read at runtime, never printed."""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
APP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
CASE = sys.argv[1] if len(sys.argv) > 1 else "ZF-2025-0031"
LABEL = sys.argv[2] if len(sys.argv) > 2 else "before"


def token(path):
    raw = path.read_text().strip()
    try:
        raw = next(v for v in json.loads(raw).values() if isinstance(v, str))
    except (ValueError, StopIteration, AttributeError):
        pass
    return raw


user, pw_ = token(Path.home() / ".ama-test-user-id"), token(Path.home() / ".ama-test-user")
WORDS = """() => {
  const p = document.querySelector('.case-tab-panel:not([hidden])');
  const text = p.innerText.replace(/\\s+/g, ' ').trim();
  const sel = ['p', '.hint', '.muted', 'details', 'li'];
  const count = {};
  for (const s of sel) count[s] = p.querySelectorAll(s).length;
  return { words: text ? text.split(' ').length : 0, count, height: Math.round(p.getBoundingClientRect().height) };
}"""
rec = {"app": APP, "case": CASE, "label": LABEL, "tabs": {}}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
    if LABEL == "after":
        # Live data, locally modified app.js: the change is not deployed (no push), so the after run swaps the local web .js assets.
        web = OUT.parents[4] / "src/api/src/zava_forward/api/web"

        def local_asset(route):
            name = route.request.url.split("?")[0].rsplit("/", 1)[-1]
            if name.endswith(".js") and (web / name).is_file():
                route.fulfill(status=200, content_type="application/javascript", body=(web / name).read_text())
            else:
                route.continue_()

        page.route("**/*.js*", local_asset)
    page.goto(APP + "/app", wait_until="domcontentloaded", timeout=60000)
    for _ in range(10):
        if page.url.startswith(APP):
            break
        page.wait_for_timeout(2000)
        e, s = page.locator('input[type="email"]:visible'), page.locator('input[type="password"]:visible')
        if e.count():
            e.first.fill(user)
        if s.count():
            s.first.fill(pw_)
        sub = page.locator('input[type="submit"]:visible, button[type="submit"]:visible')
        if sub.count():
            sub.first.click()
        page.wait_for_timeout(3000)
    rec["authenticated"] = page.url.startswith(APP)
    page.goto(APP + f"/app#/case/{CASE}")
    page.get_by_role("tab").first.wait_for(timeout=60000)
    names = [t.inner_text().strip() for t in page.get_by_role("tab").all()]
    for i in range(len(names)):
        page.get_by_role("tab").nth(i).click()
        page.wait_for_timeout(2500)
        n = page.get_by_role("tab").nth(i).inner_text().strip()
        rec["tabs"][n] = page.evaluate(WORDS)
        page.screenshot(path=str(OUT / f"{LABEL}-{n.split(' (')[0].lower().replace(' ', '-')}.png"), full_page=True)
    b.close()
(OUT / f"{LABEL}-tabs.json").write_text(json.dumps(rec, indent=1))
print(json.dumps({k: v["words"] for k, v in rec["tabs"].items()}), rec["authenticated"])
