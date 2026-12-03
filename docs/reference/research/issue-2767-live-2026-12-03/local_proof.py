"""Local synthetic proof for #2767: seed Aadi Kapoor's cases, upload in the browser, watch the live region.

Run from the repository root with the core, agents and api projects installed (or on PYTHONPATH):
    PYTHONPATH=src/core/src:src/agents/src:src/api/src:src/core/tests:src/api python3 <this file>

The server runs in this process on a scratch state directory with the synthetic test dataset only.
The Decision model is replaced by a keyword stand-in (the live model is not called), so this proves
the flow and the UI, not model quality.
"""
import json
import os
import re
import runpy
import sys
import tempfile
import threading
import time
from copy import deepcopy
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
os.environ.update(ZF_CHAT_DEMO_ACTIVATION="approved-2026-11-03", ZF_DEPLOYMENT_PROFILE="demo",
                  ZF_DEMO_SYNTHETIC_UPLOADS="1", ZF_ENV="development")

from playwright.sync_api import sync_playwright  # noqa: E402
from zava_forward.api.server import App, make_handler  # noqa: E402
from zava_forward.core import demo_document_seed as seed  # noqa: E402
from zava_forward.core.store import Store  # noqa: E402

DATA = runpy.run_path(str(ROOT / "src/core/tests/dataset.py"))["DATA"]
res = {"checks": []}


def check(name, ok, detail=""):
    res["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name, detail)


def stub_decision(text, questions, timeout=20):
    low = text.lower()
    answers = {
        "EPC": 0.95 if "energy performance certificate" in low else 0.05,
        "Survey": 0.93 if "moisture survey" in low else 0.06,
        "Design": 0.92 if "measures schedule: 1" in low else 0.07,
        "Consent": 0.94 if "signed by the resident" in low else 0.08,
    }
    time.sleep(2)
    return dict(model="keyword-stand-in", answers=answers, tokens=30)


def main():
    data = deepcopy(DATA)
    data["staff"].append(dict(code="PM-02", name="Aadi Kapoor", email="aadi@example.test",
                              role="Retrofit Programme Manager"))
    cases = []
    for n in range(10):
        c = deepcopy(data["cases"][0])
        c.update(id=f"ZF-A{n:02d}", owner="Aadi Kapoor", owner_code="PM-02", documents=[])
        cases.append(c)
    data["cases"] = cases
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "zavaforward.json"
        p.write_text(json.dumps(data))
        store = Store(str(p), os.path.join(tmp, "live.json"), os.path.join(tmp, "audit.jsonl"))
        store.ai.decision = stub_decision
        report = seed.run(store, apply=True)
        res["seed_report"] = report
        by_case = {}
        for cid in store.cases:
            docs = [d for d in store.cases[cid]["documents"] if seed.MARK in d]
            by_case[cid] = {"kinds": [d["kind"] for d in docs], "gap": docs[0][seed.MARK]["gap"] if docs else None}
        res["seeded_cases"] = by_case
        gaps = [c for c, v in by_case.items() if v["gap"]]
        check("every owned case has seeded files", all(v["kinds"] for v in by_case.values()), str(len(by_case)))
        check("at least 30% have a deliberate gap", len(gaps) / len(by_case) >= 0.3, f"{len(gaps)}/{len(by_case)}")
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(App(store, "zf-proof")))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={"width": 1440, "height": 1000})
            pg.route("https://tile.openstreetmap.org/**", lambda r: r.abort())
            errors = []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(base + "/app#/case/ZF-A00")
            pg.locator("#email").fill("aadi@example.test")
            pg.locator("#pw").fill("zf-proof")
            pg.get_by_role("button", name="Sign in", exact=True).click()
            pg.get_by_role("tab", name="Survey and assessment", exact=True).click()
            pg.get_by_role("heading", name="Documents", exact=True).wait_for()
            pg.screenshot(path=str(OUT / "screens/01-documents-before-upload.png"))
            pg.get_by_label("Type of document", exact=True).select_option("Design")
            pg.get_by_label("Choose a file", exact=True).set_input_files({
                "name": "new-design.txt", "mimeType": "text/plain",
                "buffer": b"Retrofit design and specification. Measures schedule: 1 loft insulation."})
            pg.locator("#doc-upload-source").fill("Synthetic proof")
            pg.locator("#doc-upload-source_version").fill("1")
            pg.locator("#doc-upload-reason").fill("Issue 2767 local proof")
            t0 = time.monotonic()
            pg.get_by_role("button", name="Add document", exact=True).click()
            pg.get_by_role("link", name="new-design.txt", exact=True).wait_for()
            returned = time.monotonic() - t0
            region = pg.locator("[data-doc-analysis]")
            region.locator("[data-analysis-state=queued], [data-analysis-state=running]").first.wait_for(timeout=4000)
            check("upload returns before the 2 s model call and the region shows checking",
                  returned < 2.0, f"upload returned in {returned:.2f}s")
            check("region is polite live status", region.get_attribute("role") == "status" and region.get_attribute("aria-live") == "polite")
            res["pending_text"] = region.inner_text()
            pg.screenshot(path=str(OUT / "screens/02-checking-live-region.png"))
            clicked = []
            pg.on("request", lambda r: clicked.append(r.url) if "doc-analysis" in r.url else None)
            region.locator("[data-analysis-state=done]").first.wait_for(timeout=30000)
            res["done_text"] = region.inner_text()
            check("result appears without any click", "Summary" in res["done_text"] and "likely present" in res["done_text"], res["done_text"][:120].replace("\n", " "))
            check("polling used the doc-analysis route", len(clicked) >= 1, str(len(clicked)))
            pg.screenshot(path=str(OUT / "screens/03-analysis-done.png"))
            # A seeded gap case: manual gap check shows missing items for the seeded files.
            pg.goto(base + "/app#/case/ZF-A03")
            pg.get_by_role("tab", name="Survey and assessment", exact=True).click()
            pg.get_by_role("button", name="Check Documents for Gaps", exact=True).click()
            pg.locator("[data-gap-check] li").first.wait_for(timeout=20000)
            gap_text = pg.locator("[data-gap-check]").inner_text()
            res["gap_case_text"] = gap_text
            check("seeded gap case shows Design and Consent as likely missing",
                  re.search(r"Design: likely missing", gap_text) and re.search(r"Consent: likely missing", gap_text))
            pg.screenshot(path=str(OUT / "screens/04-gap-case.png"))
            pg.goto(base + "/app#/case/ZF-A00")
            pg.get_by_role("tab", name="Survey and assessment", exact=True).click()
            pg.get_by_role("button", name="Check Documents for Gaps", exact=True).click()
            pg.locator("[data-gap-check] li").first.wait_for(timeout=20000)
            valid_text = pg.locator("[data-gap-check]").inner_text()
            check("seeded valid case shows all four items likely present", valid_text.count("likely present") == 4, valid_text[:200].replace("\n", " "))
            check("no page errors", not errors, str(errors)[:200])
            b.close()
        httpd.shutdown()
    json.dump(res, open(OUT / "local-proof-result.json", "w"), indent=2)
    sys.exit(0 if all(c["ok"] for c in res["checks"]) else 1)


main()
