"""Grounding document reader: real synthetic API, saved reference document, desktop keyboard states."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright

from checks.design_system_browser_check import ROOT, check, main, synthetic_data

SHOTS = (
    Path(os.environ.get("ZF_GROUNDING_SHOTS", "")) if os.environ.get("ZF_GROUNDING_SHOTS") else None
)


def shot(page: Page, name: str) -> None:
    if SHOTS:
        SHOTS.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(SHOTS / f"{name}.png"))


def run_browser(base: str) -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            context = browser.new_context(viewport={"width": 1280, "height": 900})
            context.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
            page = context.new_page()
            page.route("https://tile.openstreetmap.org/**", lambda route: route.abort())
            errors: list[str] = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            requests: list[str] = []
            page.on("request", lambda request: requests.append(request.url))
            page.goto(base + "/app")
            page.locator("#email").fill("sam@example.test")
            page.locator("#pw").fill("synthetic-check")
            page.locator("button[type=submit]").click()
            page.get_by_role("heading", name="My cases today").wait_for()

            sources = page.evaluate("async () => (await api('/api/law/sources')).sources || []")
            candidates = [s["source_id"] if "source_id" in s else s.get("id") for s in sources]
            check("saved reference sources are available", bool(candidates))
            from zava_forward.core.reference_grounding import DISPLAYABLE_SOURCES

            source_id = next(c for c in candidates if c in DISPLAYABLE_SOURCES)
            detail = page.evaluate("async id => await api('/api/law/sources/' + id)", source_id)
            pid = (detail.get("provisions") or detail.get("sections") or [{}])[0].get(
                "id"
            ) or f"{source_id}@v1#0001"
            citation = f"reference/{pid}"

            page.evaluate(
                """citation => {
                  const host = document.createElement('p');
                  host.id = 'reader-host';
                  host.append(window.GroundingReader.button(citation));
                  document.querySelector('main, #app').append(host);
                }""",
                citation,
            )
            opener = page.get_by_role("button", name="Read saved document").first
            opener.focus()
            page.mouse.wheel(0, 120)
            opener.press("Enter")
            dialog = page.get_by_role("dialog")
            expect(dialog).to_be_visible()
            expect(dialog.get_by_role("button", name="Close")).to_be_visible()
            page.wait_for_selector(".grounding-reader .grounding-body", timeout=15_000)
            shot(page, "reader-open")
            check(
                "rendered document has no script, form, image or frame",
                page.evaluate(
                    "() => !document.querySelector('.grounding-reader').querySelector('script,form,img,iframe,video,audio,object,embed,input')"
                ),
            )
            check(
                "focus moves inside the reader",
                page.evaluate(
                    "() => document.querySelector('.grounding-reader').contains(document.activeElement)"
                ),
            )
            dialog.get_by_role("button", name="Copy document").click()
            page.wait_for_function(
                "() => /copied/i.test(document.querySelector('.grounding-reader').textContent)"
            )
            copied = page.evaluate("() => navigator.clipboard.readText()")
            check(
                "copy document puts the document text on the clipboard",
                len(copied) > 100 and "Reference:" in copied,
            )
            shot(page, "reader-copied")
            page.keyboard.press("Escape")
            expect(dialog).to_have_count(0)
            check(
                "Escape returns focus to the opener",
                page.evaluate(
                    "() => document.activeElement.textContent.includes('Read saved document')"
                ),
            )
            opener.click()
            expect(dialog).to_be_visible()
            dialog.get_by_role("button", name="Close").first.click()
            expect(dialog).to_have_count(0)
            check(
                "Close returns focus to the opener",
                page.evaluate(
                    "() => document.activeElement.textContent.includes('Read saved document')"
                ),
            )

            page.evaluate(
                "() => { window.__realFetch = window.api; window.api = () => Promise.reject(Object.assign(new Error('x'), {status: 503})); }"
            )
            opener.click()
            expect(page.locator(".grounding-reader")).to_contain_text("could not")
            shot(page, "reader-unavailable")
            page.keyboard.press("Escape")
            check("no uncaught page errors", not errors)
            check(
                "no remote media requested while reading",
                not [u for u in requests if not u.startswith(base) and not u.startswith("data:")],
            )
            context.close()
        finally:
            browser.close()


if __name__ == "__main__":
    work = tempfile.mkdtemp(prefix="zf-law-")
    from zava_forward.core import lawstore

    law = lawstore.LawStore(str(Path(work) / "law.db"), str(Path(work) / "blobs"))
    law.seed(ROOT / "docs" / "reference" / "regulatory")
    law.close()
    main(
        run_browser,
        synthetic_data,
        env_overrides={
            "ZF_LAW_DB": str(Path(work) / "law.db"),
            "ZF_LAW_BLOBS": str(Path(work) / "blobs"),
        },
    )
    print(json.dumps({"grounding_reader": "ok"}))
