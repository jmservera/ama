"""Capture six staff-grounding answers from the live demo chat (no case, one sample each).

Credentials are read at runtime and never printed or saved. Writes the answers to the path in argv[1]
(outside the repository) and prints only kinds and sizes.
"""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

APP = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
ROOT = Path(__file__).resolve().parents[4]


def first_token(path: Path) -> str:
    raw = path.read_text().strip()
    try:
        raw = next(v for v in json.loads(raw).values() if isinstance(v, str))
    except (ValueError, StopIteration, AttributeError):
        pass
    return raw


username = first_token(Path.home() / ".ama-test-user-id")
password = first_token(Path.home() / ".ama-test-user")
pairs = {p["id"]: p for p in json.loads((ROOT / "src/agents/evals/staff_grounding.json").read_text())["evaluation_pairs"]}
skills = {
    "SG-001": "quality-evidence",
    "SG-002": "stock-prioritisation",
    "SG-003": "assessment-preparation",
    "SG-004": "funding-evidence",
    "SG-005": "works-resident-coordination",
    "SG-006": "general",
}
CALL = """async([p,b])=>{const x=await fetch(p,{method:'POST',headers:{'Content-Type':'application/json','X-ZF-CSRF':'1'},body:JSON.stringify(b)});
 const t=await x.text();let j;try{j=JSON.parse(t)}catch(e){j=t}return [x.status,j]}"""

out = {}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_context(viewport={"width": 1440, "height": 900}).new_page()
    page.goto(APP + "/app", wait_until="domcontentloaded", timeout=60000)
    for _ in range(10):
        if page.url.startswith(APP):
            break
        page.wait_for_timeout(2000)
        if page.locator('input[type="email"]:visible').count():
            page.locator('input[type="email"]:visible').first.fill(username)
        if page.locator('input[type="password"]:visible').count():
            page.locator('input[type="password"]:visible').first.fill(password)
        if page.locator('input[type="submit"]:visible, button[type="submit"]:visible').count():
            page.locator('input[type="submit"]:visible, button[type="submit"]:visible').first.click()
        page.wait_for_timeout(3000)
    assert page.url.startswith(APP)
    for sid, skill in skills.items():
        status, thread = page.evaluate(CALL, ["/api/chat/threads", {}])
        status2, answer = page.evaluate(CALL, [f"/api/chat/threads/{thread['id']}/ask", {"content": pairs[sid]["query"], "skill": skill}])
        out[sid] = {"http": status2, "question": pairs[sid]["query"], "skill": skill, "answer": answer}
        print(sid, status2, answer.get("kind") if isinstance(answer, dict) else "?", len(answer.get("citations", [])) if isinstance(answer, dict) else 0)
    browser.close()
blob = json.dumps(out)
assert password not in blob and username not in blob
Path(sys.argv[1]).write_text(blob)
