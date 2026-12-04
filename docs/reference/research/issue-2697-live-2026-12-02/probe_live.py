"""Live probe for #2697: asks the Employee assistant questions on a case as the demo test user.

Sign-in values are read from the owner's home files at run time and never printed or stored.
Usage: python3 probe_live.py OUT.json [--detail]
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
CASE = "ZF-2025-0148"
QUESTIONS = [
    ("funding-evidence", "what is blocking funding?"),
    ("quality-evidence", "what quality evidence is missing or inconsistent for this case?"),
    ("works-resident-coordination", "what does the resident need to hear next about the works?"),
    ("assessment-preparation", "what survey or design evidence is still needed?"),
    ("stock-prioritisation", "why is this home a priority for the programme?"),
    ("funding-evidence", "which funding evidence gaps need a data owner query?"),
]
home = os.path.expanduser("~")
u = open(home + "/.ama-test-user-id").read().strip()
p = open(home + "/.ama-test-user").read().strip()


def login(page):
    page.goto(H + "/sign-in")
    for _ in range(4):
        try:
            if page.locator("input[name=loginfmt]").is_visible(timeout=3000):
                page.fill("input[name=loginfmt]", u)
                page.click("input[type=submit]")
                page.wait_for_timeout(1500)
            if page.locator("input[name=passwd]").is_visible(timeout=3000):
                page.fill("input[name=passwd]", p)
                page.click("input[type=submit]")
                page.wait_for_timeout(2000)
            if page.locator("#idBtn_Back").is_visible(timeout=2000):
                page.click("#idBtn_Back")
                page.wait_for_timeout(2000)
        except Exception:
            pass
    page.wait_for_load_state("networkidle")


POST = """async ([path, body]) => { const r = await fetch(path, {method: 'POST',
  headers: {'Content-Type': 'application/json', 'X-ZF-CSRF': '1'}, body: JSON.stringify(body)});
  return {status: r.status, body: await r.json().catch(() => null)}; }"""
GET = "async (path) => { const r = await fetch(path); return {status: r.status, body: await r.json().catch(() => null)}; }"

ASK = lambda t: f"/api/chat/threads/{t}/ask"
out = {"case": CASE, "answers": []}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_context().new_page()
    login(page)
    skills = page.evaluate(GET, "/api/chat/skills")
    out["skills"] = skills
    if "--detail" in sys.argv:
        out["detail"] = page.evaluate(GET, f"/api/cases/{CASE}")
    for skill, question in QUESTIONS:
        t = page.evaluate(POST, ["/api/chat/threads", {"case_id": CASE}])
        r = page.evaluate(POST, [ASK(t["body"]["id"]), {"content": question, "skill": skill}])
        out["answers"].append({"skill": skill, "question": question, "status": r["status"], "reply": r["body"]})
    browser.close()
json.dump(out, open(sys.argv[1], "w"), indent=1)
for a in out["answers"]:
    b = a["reply"] or {}
    print(a["skill"], a["status"], b.get("kind"), len(b.get("citations") or []), (b.get("reply") or "")[:100].replace("\n", " "))
