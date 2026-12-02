"""Case Documents tab: result placement, focus, gap wording and official reference links (Refs #2705)."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from playwright.sync_api import Page, Route, expect, sync_playwright

from checks.design_system_browser_check import ROOT, check, main, synthetic_data

SHOTS = Path(os.environ["ZF_DOCUMENTS_SHOTS"]) if os.environ.get("ZF_DOCUMENTS_SHOTS") else None
KINDS = ("EPC", "Survey", "Design", "Consent")


def shot(page: Page, name: str) -> None:
    if SHOTS:
        SHOTS.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(SHOTS / f"{name}.png"))


def upload(page: Page, kind: str, name: str) -> None:
    page.get_by_label("Type of document", exact=True).select_option(kind)
    page.get_by_label("Choose a file", exact=True).set_input_files(
        {"name": name, "mimeType": "text/plain", "buffer": f"Constructed {kind} text.".encode()}
    )
    page.locator("#doc-upload-source").fill("Constructed browser fixture")
    page.locator("#doc-upload-source_version").fill("1")
    page.locator("#doc-upload-reason").fill("Documents tab check")
    page.get_by_role("button", name="Add document", exact=True).click()
    page.get_by_role("link", name=name, exact=True).wait_for()


def run_browser(base: str) -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.route("https://tile.openstreetmap.org/**", lambda route: route.abort())
            errors: list[str] = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(base + "/app#/case/ZF-1?tab=survey")
            page.locator("#email").fill("sam@example.test")
            page.locator("#pw").fill("synthetic-check")
            page.get_by_role("button", name="Sign in", exact=True).click()
            page.get_by_role("tab", name="Survey and assessment", exact=True).click()
            for index, kind in enumerate(KINDS):
                upload(page, kind, f"constructed-{kind.lower()}-{index}.txt")
            for index in range(8):
                upload(page, "Other", f"padding-{index}.txt")

            row = page.locator("li[data-document-id]", has_text="constructed-survey-1.txt")
            row.get_by_role("button", name="Read with AI", exact=True).click()
            result = row.locator("[data-document-text]")
            result.wait_for()
            shot(page, "read-under-row")
            check(
                "Read with AI result sits inside its document row",
                row.locator("[aria-live=polite]").count() == 1,
            )
            check(
                "focus moves to the result",
                page.evaluate(
                    "() => document.activeElement?.getAttribute('aria-live') === 'polite'"
                    " && !!document.activeElement.closest('li[data-document-id]')"
                ),
            )
            check(
                "result is inside the viewport",
                result.evaluate(
                    "el => { const r = el.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }"
                ),
            )
            links = row.locator("[data-reference-links]")
            expect(links).to_contain_text("Official references for Survey")
            check(
                "AI read links official reference documents",
                links.get_by_role("button", name="Read saved document", exact=False).count() >= 1
                and links.get_by_role("link", name="Official source").count() >= 1,
            )
            links.get_by_role("button").first.click()
            dialog = page.get_by_role("dialog")
            expect(dialog).to_be_visible()
            page.wait_for_selector(".grounding-reader .grounding-body", timeout=15_000)
            shot(page, "read-reference-document")
            page.keyboard.press("Escape")
            expect(dialog).to_have_count(0)

            def as_decision(route: Route) -> None:
                body = route.fetch().json()
                body.update(source="decision", model="microsoft-decision-1.1", model_calls=1)
                for item in body["items"]:
                    item.update(probability=0.5, status="uncertain", source=None)
                route.fulfill(json=body)

            # The synthetic server has no model, so the proposed-answer shape is constructed.
            page.route("**/api/cases/ZF-1/gap-check", as_decision)
            page.get_by_role("button", name="Check Documents for Gaps", exact=True).click()
            gap = page.locator("[data-gap-check]")
            gap.get_by_role("list").first.wait_for()
            shot(page, "gap-check")
            text = gap.inner_text()
            check(
                "gap wording names the AI estimate, no approval, unchanged case and next step",
                all(
                    phrase in text
                    for phrase in (
                        "AI estimate and a suggestion",
                        "A person has not approved it",
                        "The case and its documents are unchanged",
                        "Next: ",
                    )
                ),
            )
            check("old ambiguous wording is gone", "Unapproved. No record changed." not in text)
            for kind in KINDS:
                item = gap.locator("li", has_text=f"{kind}:").first
                check(
                    f"{kind} gap row links official references",
                    item.locator("[data-reference-links] a", has_text="Official source").count()
                    >= 1,
                )
            check("no uncaught page errors", not errors)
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
    print(json.dumps({"documents_tab": "ok"}))
