"""Local Playwright proof for issue 2771 against the new build and synthetic case data.

Run from src/api with the PYTHONPATH used by the unit tests. Writes JSON and screenshots next to this file.
"""

import json
import os
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import release_support
import test_mvp
from playwright.sync_api import sync_playwright
from zava_forward.api.server import App, make_handler
from zava_forward.core.store import Store

OUT = Path(__file__).resolve().parent


def main() -> None:
    tmp = tempfile.mkdtemp()
    path = Path(tmp) / "zavaforward.json"
    path.write_text(json.dumps(test_mvp.DATA))
    store = Store(str(path), os.path.join(tmp, "live.json"), os.path.join(tmp, "audit.jsonl"))
    release_support.install(store)
    store.cases["ZF-1"]["resident"]["email"] = "pat+demo@example.test"
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(App(store, "zf-test")))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    record: dict[str, object] = {"synthetic": True, "case": "ZF-1"}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.add_init_script("window.__opened = []; window.open = (...a) => { window.__opened.push(a); return null; };")
        sends = []
        page.on("request", lambda r: sends.append(r.url) if "/send" in r.url or "outlook" in r.url else None)
        page.goto(base + "/app")
        page.get_by_label("Work email", exact=True).fill("sam@example.test")
        page.get_by_label("Password", exact=True).fill("zf-test")
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.goto(base + "/app#/case/ZF-1")
        page.get_by_role("tab", name="Resident", exact=False).click()
        page.get_by_role("button", name="Draft with AI", exact=True).click()
        page.get_by_role("button", name="Send Email", exact=True).wait_for()
        draft = page.get_by_label("Draft", exact=True)
        text = draft.input_value()
        draft.fill(text + "\nEdited by the officer: please call first & bring ID?")
        page.get_by_role("button", name="Send Email", exact=True).click()
        page.get_by_role("button", name="Send Email", exact=True).scroll_into_view_if_needed()
        page.screenshot(path=str(OUT / "local-draft-send-email.png"))
        opened = page.evaluate("window.__opened")
        url, target, features = opened[0]
        parts = urlsplit(url)
        qs = parse_qs(parts.query, keep_blank_values=True)
        record.update(
            draft_text=text,
            window_open_calls=len(opened),
            origin_and_path=f"{parts.scheme}://{parts.netloc}{parts.path}",
            target=target,
            features=features,
            query_keys=list(qs),
            to=qs.get("to", [""])[0],
            subject=qs["subject"][0],
            body_roundtrip_has_edit="please call first & bring ID?" in qs["body"][0],
            raw_url_has_no_raw_space="%20" in url and " " not in url,
            to_plus_is_percent_encoded="to=pat%2Bdemo%40example.test" in url,
            status=page.get_by_role("status").filter(has_text="Outlook opened").inner_text(),
            network_requests_to_send_or_outlook=sends,
            case_resident_email_visible=store.cases["ZF-1"]["resident"].get("email"),
        )
        page.get_by_role("button", name="Send Email", exact=True).focus()
        record["button_keyboard_reachable"] = page.evaluate(
            "document.activeElement && document.activeElement.textContent"
        )
        browser.close()
    httpd.shutdown()
    (OUT / "local-proof.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({k: v for k, v in record.items() if k != "draft_text"}, indent=2))


if __name__ == "__main__":
    main()
