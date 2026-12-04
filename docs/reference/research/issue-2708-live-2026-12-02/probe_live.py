"""Live probe for #2708: asks the Employee assistant questions on a case as the demo test user.

Sign-in values are read from the owner's home files at run time and never printed or stored.
Usage: python3 probe_live.py OUT.json [--detail]
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
CASES = ["ZF-2025-0148", "ZF-2025-0031", "ZF-2025-0001"]
QUESTIONS = [
    ("assessment-preparation", "what survey or design evidence is still needed?"),
    ("assessment-preparation", "what should the assessor check before the visit?"),
    ("assessment-preparation", "summarise the technical design status for assessment"),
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
out = {"answers": []}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_context().new_page()
    login(page)
    skills = page.evaluate(GET, "/api/chat/skills")
    out["skills"] = skills
    for CASE in CASES:
        for skill, question in QUESTIONS:
            t = page.evaluate(POST, ["/api/chat/threads", {"case_id": CASE}])
            if t["status"] != 200:
                out["answers"].append({"case": CASE, "skill": skill, "question": question, "status": t["status"], "reply": t["body"]})
                continue
            r = page.evaluate(POST, [ASK(t["body"]["id"]), {"content": question, "skill": skill}])
            out["answers"].append({"case": CASE, "skill": skill, "question": question, "status": r["status"], "reply": r["body"]})
    browser.close()
json.dump(out, open(sys.argv[1], "w"), indent=1)
for a in out["answers"]:
    b = a["reply"] or {}
    print(a["case"], a["skill"], a["status"], b.get("kind"), len(b.get("citations") or []), (b.get("reply") or "")[:100].replace("\n", " "))
