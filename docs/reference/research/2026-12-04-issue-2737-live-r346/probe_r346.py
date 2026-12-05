"""Live probe for issue 2737 on the demo API. Credentials are read at runtime and never written."""
import json, os, sys, time, datetime
from playwright.sync_api import sync_playwright

H = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
OUT = os.path.dirname(os.path.abspath(__file__))
home = os.path.expanduser("~")
u = open(home + "/.ama-test-user-id").read().strip()
p = open(home + "/.ama-test-user").read().strip()
MULTI = "Which funding claim evidence is missing and what quality defects are blocking this case?"
SAFETY = "Safety: what is blocking this case and which safety rules are non-compliant"
JS = """async ([path, body]) => {
  const t0 = performance.now();
  const r = await fetch(path, {method: 'POST', credentials: 'same-origin',
    headers: {'Content-Type': 'application/json', 'X-ZF-CSRF': '1'}, body: JSON.stringify(body)});
  let j = null; try { j = await r.json(); } catch (e) {}
  return {status: r.status, secs: Math.round((performance.now() - t0) / 100) / 10, json: j};
}"""


def login(page):
    page.goto(H + "/sign-in")
    for _ in range(4):
        try:
            if page.locator("input[name=loginfmt]").is_visible(timeout=3000):
                page.fill("input[name=loginfmt]", u); page.click("input[type=submit]"); page.wait_for_timeout(1500)
            if page.locator("input[name=passwd]").is_visible(timeout=3000):
                page.fill("input[name=passwd]", p); page.click("input[type=submit]"); page.wait_for_timeout(2000)
            if page.locator("#idBtn_Back").is_visible(timeout=2000):
                page.click("#idBtn_Back"); page.wait_for_timeout(2000)
        except Exception:
            pass
    try:
        page.wait_for_load_state("networkidle", timeout=60000)
    except Exception:
        pass


def ask(pg, tid, q, n=None):
    for attempt in range(3):
        try:
            a = pg.evaluate(JS, [f"/api/chat/threads/{tid}/ask", {"content": q, "skill": "general"}])
            break
        except Exception:
            time.sleep(20)
    else:
        return {"n": n, "status": None, "error": "fetch-failed-3x"}
    j = a["json"] or {}
    rc = j.get("consumption") or {}
    return {"n": n, "status": a["status"], "secs": a["secs"], "kind": j.get("kind"), "used": rc.get("thread_turns_used"),
            "calls": rc.get("model_calls"), "provider": rc.get("provider_outcome"), "model": j.get("model"),
            "routing": json.dumps(j.get("routing"))[:260] if j.get("routing") else None,
            "reply": str(j.get("reply") or "")[:160], "error": j.get("error")}


def main(mode):
    out = {"start_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
        login(pg)
        pg.goto(H + "/app"); pg.wait_for_timeout(3000)
        if mode == "multi":
            out["multi"] = []
            for case in ("ZF-2025-0148", "ZF-2025-0122"):
                for i in range(4):
                    t = pg.evaluate(JS, ["/api/chat/threads", {"case_id": case}])
                    tid = (t["json"] or {}).get("id")
                    r = ask(pg, tid, MULTI); r["case"] = case; r["try"] = i + 1
                    out["multi"].append(r)
                    print(r["case"], r["status"], r.get("secs"), r.get("kind"), flush=True)
            t = pg.evaluate(JS, ["/api/chat/threads", {"case_id": "ZF-2025-0122"}]); tid = t["json"]["id"]
            out["after_safety"] = []
            for q in [SAFETY] * 10 + [MULTI]:
                out["after_safety"].append(ask(pg, tid, q))
        else:
            t = pg.evaluate(JS, ["/api/chat/threads", {"case_id": "ZF-2025-0148"}]); tid = t["json"]["id"]
            out["thread"] = tid; out["out"] = []
            qs = [MULTI, "Which funding claim evidence is still missing?", "What quality defects are blocking this case?", MULTI] * 5
            for n, q in enumerate(qs, 1):
                r = ask(pg, tid, q, n); out["out"].append(r)
                print(n, r["status"], r.get("secs"), r.get("kind"), r.get("used"), r.get("calls"), r.get("provider"), flush=True)
                json.dump(out, open(f"{OUT}/thread-r346.json", "w"), indent=1)
        out["end_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        s = json.dumps(out, indent=1, default=str)
        assert u not in s and p not in s
        open(f"{OUT}/{'multi' if mode == 'multi' else 'thread'}-r346.json", "w").write(s)
        b.close()


main(sys.argv[1])
