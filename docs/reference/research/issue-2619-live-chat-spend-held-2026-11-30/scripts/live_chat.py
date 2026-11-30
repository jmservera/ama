"""Live chat probe for #2619. Reads sign-in values at runtime; never prints them. Synthetic demo data only."""
import json
import os
import sys

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "plain-language-live-153-2026-11-18", "scripts"
    ),
)
from audit import H, login  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
home = os.path.expanduser("~")
QUESTION = "Why is this case blocked and what is the next step?"


def post(pg, path, body):
    return pg.evaluate(
        """async ([p, b]) => { const r = await fetch(p, {method: "POST", headers: {"Content-Type": "application/json", "X-ZF-CSRF": "1"}, body: JSON.stringify(b)}); return {status: r.status, text: await r.text()}; }""",
        [path, body],
    )


log = []
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    user = open(home + "/.ama-test-user-id").read().strip()
    secret = open(home + "/.ama-test-user").read().strip()
    try:
        login(pg, user, secret, H + "/sign-in")
    except Exception:
        pg.wait_for_timeout(3000)
    pg.screenshot(path=OUT + "/screens/01-signed-in.png")
    thread = post(pg, "/api/chat/threads", {"case_id": "ZF-2025-0218"})
    tid = json.loads(thread["text"]).get("id")
    log.append({"step": "thread", "status": thread["status"]})
    ask = post(pg, f"/api/chat/threads/{tid}/ask", {"content": QUESTION, "skill": "general"})
    body = json.loads(ask["text"])
    keep = {k: body.get(k) for k in ("kind", "reply", "model", "answer_origin", "workflow_only")}
    keep["provider_outcome"] = (body.get("consumption") or {}).get("provider_outcome")
    keep["model_calls"] = (body.get("consumption") or {}).get("model_calls")
    log.append({"step": "ask", "status": ask["status"], "answer": keep})
    print(json.dumps(log, indent=1)[:3000])
    json.dump(log, open(OUT + "/live-chat.json", "w"), indent=1)
    browser.close()
