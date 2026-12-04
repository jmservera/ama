"""Bounded shared-IA checks against the real API and constructed public fixtures."""

from __future__ import annotations

import copy
import json
import os
import runpy
from pathlib import Path
from typing import Any

from playwright.sync_api import Page, Route, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from checks.design_system_browser_check import ROOT, check, main

MANIFEST = json.loads(Path(__file__).with_name("workbench-manifest.json").read_text())


def synthetic_data() -> dict[str, Any]:
    data: dict[str, Any] = copy.deepcopy(
        runpy.run_path(str(ROOT / "src/core/tests/dataset.py"))["DATA"]
    )
    data["as_of"] = "2026-10-16"
    data["cases"] = [data["cases"][0], data["cases"][3], data["cases"][4]]
    for case, surname in zip(data["cases"], ("Cedar", "Birch", "Alder"), strict=True):
        case["resident"]["name"] = f"Pat {surname}"
    data["cases"][2]["contractor"]["name"] = "Other Ltd"
    data["staff"] = [
        {
            "code": role["code"],
            "name": role["role"] + " Example",
            "email": role["email"],
            "role": role["role"],
            **({"contractor": "Test Ltd"} if role["role"] == "Contractor" else {}),
        }
        for role in MANIFEST["roles"]
    ]
    data["staff"].append(
        dict(
            code="OTHER",
            name="Other Contractor",
            email="other@example.test",
            role="Contractor",
            contractor="Other Ltd",
        )
    )
    for case in data["cases"]:
        owner = next(user for user in data["staff"] if user["code"] == case["owner_code"])
        case["owner"] = owner["name"]
        case["home"].update(lat=0, lon=0)
    data["cases"][1]["hazards"][0]["source"] = "Synthetic-source-" + "x" * 180
    data["cases"][0].update(stage_since="2026-10-15", reason="SYN-NEW-WORK")
    data["cases"][0]["documents"] = [dict(id="SYN-EPC-76", kind="EPC", at="2026-09-15", version=2)]
    data["cases"][1]["hazards"][0].update(
        aware_at="2026-10-15T12:00:00Z", response_due_at="2026-10-15T18:00:00Z"
    )
    return data


def ids(page: Page) -> list[str]:
    values = page.locator(".item").evaluate_all(
        "els => els.map(el => decodeURIComponent(el.getAttribute('href').split('/').pop()))"
    )
    if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
        raise TypeError("Case links must produce a list of string IDs")
    return [value for value in values if isinstance(value, str)]


def wait_cases(page: Page, count: int) -> None:
    page.wait_for_function(
        """count => document.querySelectorAll('.item').length === count
        && document.querySelector('#workspace-status').textContent.includes(`${count} case`)""",
        arg=count,
    )


def wait_queue_result(
    page: Page, queue: str, expected: list[str], *, timeout_ms: float | None = None
) -> None:
    """Wait until the rendered list is the named queue with exactly the expected IDs, in order."""
    try:
        page.wait_for_function(
            """({queue, expected}) => {
                const status = document.querySelector('#workspace-status').textContent;
                const word = expected.length === 1 ? 'case' : 'cases';
                const rendered = [...document.querySelectorAll('.item')].map(
                    el => decodeURIComponent(el.getAttribute('href').split('/').pop()));
                return status.includes(`Work queue: ${queue}. Order:`)
                    && status.includes(`. ${expected.length} ${word}. Workflow stage:`)
                    && rendered.length === expected.length
                    && rendered.every((id, index) => id === expected[index]);
            }""",
            arg={"queue": queue, "expected": expected},
            timeout=timeout_ms,
        )
    except PlaywrightTimeoutError as error:
        status = page.locator("#workspace-status").text_content()
        raise AssertionError(
            f"{queue} queue rendered result not reached: expected IDs {expected}, "
            f"observed IDs {ids(page)}, status {status!r}"
        ) from error


def reflow(page: Page, label: str) -> None:
    check(
        label,
        page.evaluate("() => document.documentElement.scrollWidth <= innerWidth")
        and page.locator("#nav").is_visible(),
    )


EMPTY_WIDTHS = (320, 390, 1280)


EMPTY_UNCLIPPED_JS = """el => {
    if (el.scrollHeight > el.clientHeight + 1) return false;
    const r = el.getBoundingClientRect();
    for (let a = el.parentElement; a && a !== document.body && a !== document.documentElement;
         a = a.parentElement) {
        if (getComputedStyle(a).overflowY === 'visible') continue;
        const p = a.getBoundingClientRect();
        if (r.top < p.top - 1 || r.bottom > p.bottom + 1) return false;
    }
    return true;
}"""


def own_queue_empty_failures(page: Page, *, expect_empty: bool) -> list[str]:
    """Observe the own-queue empty explanation at the page's current viewport."""
    empty = page.locator("li.empty")
    if not expect_empty:
        return [] if empty.count() == 0 else ["empty explanation shown for a nonempty queue"]
    failures: list[str] = []
    empty.wait_for(state="attached")
    if empty.count() != 1:
        return [f"expected one empty explanation, found {empty.count()}"]
    if not empty.is_visible():
        return ["empty explanation is not visible"]
    text = empty.inner_text()
    if "No open cases are assigned to you" not in text:
        failures.append("assigned-queue explanation missing")
    if "unknown" not in text:
        failures.append("unknown coverage not stated")
    if "declared gap" in text:
        failures.append("coverage gap invented")
    box = empty.bounding_box()
    viewport = page.viewport_size
    if box is None or viewport is None or box["width"] <= 0 or box["height"] <= 0:
        failures.append("empty explanation has no rendered size")
    elif box["x"] < 0 or box["x"] + box["width"] > viewport["width"]:
        failures.append("empty explanation extends outside the viewport")
    if not empty.evaluate("el => el.scrollWidth <= el.clientWidth"):
        failures.append("empty explanation overflows its box")
    if not empty.evaluate(EMPTY_UNCLIPPED_JS):
        failures.append("empty explanation is clipped vertically")
    if not page.evaluate("() => document.documentElement.scrollWidth <= innerWidth"):
        failures.append("page scrolls horizontally")
    return failures


def queue_signal_checks(page: Page, base: str) -> None:
    failures: list[str] = []
    page.get_by_text("Queue definitions", exact=True).click()
    definitions = page.locator(".side details").inner_text()
    for width in (320, 390, 1280):
        page.set_viewport_size({"width": width, "height": 900})
        reflow(page, f"issue 77 expanded definitions reflow {width}px")
        explanation = page.locator(".side details dd").first.bounding_box()
        check(
            f"issue 77 definitions readable column {width}px",
            explanation is not None and explanation["width"] >= 150,
        )
    page.emulate_media(reduced_motion="reduce")
    check(
        "issue 77 existing reduced-motion preference retained",
        page.evaluate(
            "() => getComputedStyle(document.documentElement).getPropertyValue('--motion').trim()"
        )
        == "0s",
    )
    page.emulate_media(reduced_motion="no-preference")
    for signal in (
        "Safety issue open",
        "Needs extra support",
        "Waiting 60+ days",
        "No resident decision yet",
        "Funding not confirmed",
    ):
        if signal not in definitions:
            failures.append(f"visible definition: {signal}")
    page.locator("#f-stage").select_option("Contacting resident")
    page.locator("#f-q").fill("Cedar")
    wait_cases(page, 1)
    scope = page.locator("#workspace-status").inner_text()
    for text in (
        "Perspective: Resident Liaison Officer",
        "Workflow stage: Contacting resident",
        "Search: Cedar",
        "All-cases scope: on",
        "narrows",
    ):
        if text not in scope:
            failures.append(f"explicit scope: {text}")

    with page.expect_response(
        lambda response: "/api/cases?" in response.url and "sort=name" in response.url
    ) as reset:
        page.locator("#reset-queue").click()
    page.wait_for_function(
        "() => document.querySelector('#workspace-status').textContent.includes('Search: none')"
    )
    request_url = reset.value.url
    if not (
        ids(page) == ["ZF-5", "ZF-4", "ZF-1"]
        and page.url.endswith("#/all")
        and "view=all" in request_url
        and "offset=0" in request_url
        and "after=" not in request_url
        and page.locator("#f-stage").input_value() == ""
        and page.locator("#f-q").input_value() == ""
        and page.locator("#reset-queue").evaluate("el => el === document.activeElement")
        and "synthetic-default-contract" in page.locator("#workspace-status").inner_text()
    ):
        failures.append("versioned all/name default exact IDs/order/scope/first-page/focus")
    screenshots = os.environ.get("ZF_QUEUE_SCREENSHOTS")
    if screenshots:
        Path(screenshots).mkdir(parents=True, exist_ok=True)
        page.get_by_text("Queue definitions", exact=True).click()
        page.screenshot(path=str(Path(screenshots) / "queue-default.png"), full_page=True)

    for case_id in ("ZF-4", "ZF-1"):
        detail = page.request.get(base + f"/api/cases/{case_id}").json()
        page.locator(f'.item[href="#/case/{case_id}"]').click()
        page.get_by_role("tab", name="Blockers and safety", exact=False).click()
        page.get_by_role("heading", name="Recorded task context", exact=True).wait_for()
        context = page.locator("[aria-label='Recorded task context']")
        suggestion = page.locator("section").filter(
            has=page.get_by_role("heading", name="Who could take this on", exact=True)
        )
        if detail["work"]["reason"] not in context.inner_text():
            failures.append(f"{case_id} selected rationale from own API record")
        page.get_by_role("tab", name="Quality and handover", exact=True).click()
        expected = [f"{item['name']}, {item['role']}" for item in detail["suggestions"]]
        if not expected or suggestion.locator("li strong").all_inner_texts() != expected:
            failures.append(f"{case_id} exact proposed reviewers from own API record")
        if case_id == "ZF-1" and "Bea Safe" in context.inner_text():
            failures.append("previous safety-case rationale leaked")
        if screenshots and case_id == "ZF-1":
            page.screenshot(path=str(Path(screenshots) / "selected-case.png"), full_page=True)
        page.get_by_role("link", name="Back to the list", exact=True).click()
        page.locator(".item").first.wait_for()

    def no_reviewers(route: Route) -> None:
        response = route.fetch()
        payload = response.json()
        payload["suggestions"] = []
        route.fulfill(response=response, json=payload)

    page.route("**/api/cases/ZF-1", no_reviewers, times=1)
    page.locator('.item[href="#/case/ZF-1"]').click()
    page.get_by_role("tab", name="Quality and handover", exact=True).click()
    page.get_by_role("heading", name="Who could take this on", exact=True).wait_for()
    if (
        page.get_by_text(
            "Proposed owner: Unknown. No reviewer is supplied for this case. "
            "The current owner keeps responsibility.",
            exact=True,
        ).count()
        != 1
    ):
        failures.append("empty proposed-owner state is explicit, not an assignment")
    page.get_by_role("link", name="Back to the list", exact=True).click()
    page.locator(".item").first.wait_for()
    check(f"issue 77 exact behavioral criteria; failures={failures}", not failures)


def mutated_empty_failures(
    page: Page, prop: str, value: str, *, clip: bool = False
) -> list[str]:
    """Observe a constructed test-page mutation of the empty explanation, then restore its style."""
    empty = page.locator("li.empty")
    original = empty.evaluate("el => el.getAttribute('style')")
    try:
        empty.evaluate(
            "(el, [prop, value, clip]) => {"
            " el.style.setProperty(prop, value);"
            " if (clip) el.style.setProperty('overflow', 'hidden'); }",
            [prop, value, clip],
        )
        return own_queue_empty_failures(page, expect_empty=True)
    finally:
        empty.evaluate(
            "(el, original) => original === null ? el.removeAttribute('style')"
            " : el.setAttribute('style', original)",
            original,
        )


def run_browser(base: str) -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        errors: list[str] = []
        held: list[Route] = []
        negative_done = False
        try:
            for role in MANIFEST["roles"]:
                context = browser.new_context(viewport={"width": 1280, "height": 900})
                page = context.new_page()
                page.on("pageerror", lambda error: errors.append(str(error)))
                briefings: list[Route] = []
                if role["role"] == "Resident Liaison Officer":
                    page.route(
                        "**/api/briefing",
                        lambda route, _request, pending=briefings: pending.append(route),
                    )
                page.goto(base + "/app")
                page.locator("#email").fill(role["email"])
                page.locator("#pw").fill("synthetic-check")
                page.locator("button[type=submit]").click()
                page.get_by_role(
                    "heading",
                    name="Your jobs" if role["role"] == "Contractor" else "My cases today",
                    exact=True,
                ).wait_for()
                page.wait_for_function(
                    "n => document.querySelectorAll('.item').length === n", arg=len(role["ids"])
                )
                check(f"{role['role']} independent own IDs/order", ids(page) == role["ids"])
                if role["role"] != "Contractor":
                    for width in EMPTY_WIDTHS:
                        page.set_viewport_size({"width": width, "height": 900})
                        failures = own_queue_empty_failures(page, expect_empty=not role["ids"])
                        check(
                            f"{role['role']} empty explanation only when the own queue is empty, "
                            f"unknown coverage never declared unrepresented, visible and wrapped "
                            f"at {width}px; failures={failures}",
                            not failures,
                        )
                    if not role["ids"] and not negative_done:
                        negative_done = True
                        page.set_viewport_size({"width": 320, "height": 900})
                        hidden = mutated_empty_failures(page, "display", "none")
                        clipped = mutated_empty_failures(page, "height", "12px", clip=True)
                        page.set_viewport_size({"width": 1280, "height": 900})
                        check(
                            "constructed test-page mutation hiding the narrow empty explanation "
                            f"is caught; failures={hidden}",
                            bool(hidden) and not own_queue_empty_failures(page, expect_empty=True),
                        )
                        check(
                            "constructed test-page mutation clipping the narrow empty explanation "
                            f"vertically is caught for the clipping reason; failures={clipped}",
                            "empty explanation is clipped vertically" in clipped
                            and not own_queue_empty_failures(page, expect_empty=True),
                        )
                check(
                    f"{role['role']} exact server-described navigation",
                    page.locator("#nav a").evaluate_all(
                        "els => els.map(el => el.getAttribute('href'))"
                    )
                    == role["navigation"],
                )
                check(
                    f"{role['role']} current own queue",
                    page.locator("#nav [aria-current=page]").get_attribute("href") == "#/",
                )
                finance = page.request.get(base + "/api/finance")
                check(
                    f"{role['role']} existing Finance endpoint authority",
                    finance.status == (200 if "#/finance" in role["navigation"] else 403),
                )
                if role["role"] == "Contractor":
                    detail = page.request.get(base + "/api/cases/ZF-4").json()
                    check(
                        "contractor projection and other-provider scope unchanged",
                        "resident" not in detail
                        and "hazards" not in detail
                        and page.request.get(base + "/api/cases/ZF-5").status == 404,
                    )
                if role["role"] == "Building Safety Liaison":
                    page.goto(base + "/app#/case/ZF-4")
                    page.get_by_role(
                        "heading", name="Safety referrals and stopped retrofit work"
                    ).wait_for()
                    check(
                        "safety-role permitted deep link", page.locator("#hz-source").is_visible()
                    )
                if role["role"] == "Grants and Evidence Officer":
                    page.get_by_role("link", name="Finance", exact=True).click()
                    page.wait_for_url("**#/finance")
                    page.wait_for_function(
                        "() => document.querySelector('#nav [aria-current=page]')"
                        ".getAttribute('href') === '#/finance'"
                    )
                if role["role"] != "Resident Liaison Officer":
                    context.close()
                    continue

                wait_cases(page, 2)
                briefing = page.locator("section.ai").filter(
                    has=page.get_by_role("heading", name="Today's briefing", exact=True)
                )
                loading = briefing.get_by_text("Reading case summaries...", exact=True)
                loading.wait_for(state="visible")
                check("initial briefing held before queue navigation", len(briefings) == 1)
                briefing_payload = {
                    "label": "Synthetic check",
                    "scope_label": "My assigned cases",
                    "case_count": 2,
                    "summary_count": 2,
                }
                page.get_by_role("link", name="All cases", exact=True).click()
                wait_cases(page, 3)
                page.get_by_role("link", name="My cases", exact=True).click()
                wait_cases(page, 2)
                check("cancelled briefing retried on each queue return", len(briefings) == 3)
                briefings[-1].fulfill(
                    json={**briefing_payload, "text": "Current synthetic briefing"}
                )
                page.get_by_text("Current synthetic briefing", exact=True).wait_for()
                check(
                    "recovered briefing renders scope and counts",
                    briefing.get_by_role(
                        "heading", name="My assigned cases", exact=True
                    ).is_visible()
                    and briefing.get_by_text(
                        "2 permitted open cases. 2 included in this summary (up to 8).",
                        exact=True,
                    ).is_visible(),
                )
                for obsolete in briefings[:-1]:
                    obsolete.fulfill(
                        json={**briefing_payload, "text": "Obsolete synthetic briefing"}
                    )
                page.wait_for_timeout(100)
                check(
                    "late cancelled briefings cannot replace the recovered briefing",
                    page.get_by_role("heading", name="Today's briefing", exact=True).count() == 1
                    and page.get_by_text("Current synthetic briefing", exact=True).is_visible()
                    and loading.count() == 0
                    and page.get_by_text("Obsolete synthetic briefing", exact=True).count() == 0,
                )
                page.get_by_role("link", name="All cases", exact=True).click()
                wait_cases(page, 3)
                page.get_by_role("link", name="My cases", exact=True).click()
                wait_cases(page, 2)
                check(
                    "completed briefing stays cached across queue navigation",
                    len(briefings) == 3
                    and page.get_by_text("Current synthetic briefing", exact=True).is_visible(),
                )
                page.unroute("**/api/briefing")
                page.route(
                    "**/api/briefing?mode=workflow",
                    lambda route: route.fulfill(
                        status=503, json={"error": "Synthetic briefing failure"}
                    ),
                    times=1,
                )
                page.locator("#wf-mode").select_option("workflow")
                briefing.get_by_role("status").filter(
                    has_text="Synthetic briefing failure"
                ).wait_for()
                refresh = briefing.get_by_role("button", name="Refresh briefing", exact=True)
                check(
                    "failed mode change retains the previous briefing and refresh control",
                    briefing.get_by_text("Current synthetic briefing", exact=True).is_visible()
                    and refresh.is_enabled()
                    and briefing.get_by_role(
                        "button", name="Try loading briefing again", exact=True
                    ).count() == 0,
                )
                page.route(
                    "**/api/briefing?mode=workflow",
                    lambda route, _request, payload=briefing_payload: route.fulfill(
                        json={**payload, "text": "Retried synthetic briefing"}
                    ),
                    times=1,
                )
                with page.expect_request("**/api/briefing?mode=workflow"):
                    refresh.click()
                page.get_by_text("Retried synthetic briefing", exact=True).wait_for()
                check(
                    "briefing failure explicitly retries in the selected workflow mode",
                    page.locator("#wf-mode").input_value() == "workflow"
                    and briefing.get_by_text("Current synthetic briefing", exact=True).count()
                    == 0
                    and page.get_by_role("status").filter(
                        has_text="Synthetic briefing failure"
                    ).count() == 0,
                )
                page.route(
                    "**/api/briefing",
                    lambda route: route.fulfill(
                        status=503, json={"error": "Synthetic initial briefing failure"}
                    ),
                    times=1,
                )
                page.reload()
                wait_cases(page, 2)
                briefing.get_by_role("status").filter(
                    has_text="Synthetic initial briefing failure"
                ).wait_for()
                check(
                    "initial briefing failure has no cached content or refresh control",
                    briefing.locator(".briefing-statements").count() == 0
                    and briefing.get_by_role(
                        "button", name="Refresh briefing", exact=True
                    ).count() == 0,
                )
                page.route(
                    "**/api/briefing",
                    lambda route, _request, payload=briefing_payload: route.fulfill(
                        json={**payload, "text": "Retried initial synthetic briefing"}
                    ),
                    times=1,
                )
                with page.expect_request("**/api/briefing"):
                    briefing.get_by_role(
                        "button", name="Try loading briefing again", exact=True
                    ).click()
                briefing.get_by_text("Retried initial synthetic briefing", exact=True).wait_for()
                check(
                    "initial briefing failure explicitly retries and clears its error",
                    page.locator("#wf-mode").input_value() == "ai"
                    and briefing.get_by_role("status").filter(
                        has_text="Synthetic initial briefing failure"
                    ).count() == 0
                    and briefing.get_by_role(
                        "button", name="Refresh briefing", exact=True
                    ).is_enabled(),
                )
                before = page.request.get(base + "/api/cases/ZF-4").json()
                page.locator(".skip-link").focus()
                page.keyboard.press("Enter")
                check(
                    "keyboard skip focuses main without changing route",
                    page.locator("#app").evaluate("el => el === document.activeElement"),
                )
                for width in MANIFEST["widths"]:
                    page.set_viewport_size({"width": width, "height": 900})
                    reflow(page, f"own queue reflow {width}px")
                    check(
                        f"safety marker retained {width}px",
                        page.locator(".item .flag.danger").is_visible(),
                    )
                    page.locator('.item[href="#/case/ZF-4"]').focus()
                    page.keyboard.press("Enter")
                    safety = page.get_by_role(
                        "heading", name="Safety referrals and stopped retrofit work"
                    )
                    safety.wait_for()
                    reflow(page, f"hazard case reflow {width}px with long source")
                    check(
                        f"safety controls expanded before routine forms {width}px",
                        page.locator("#hz-source").is_visible()
                        and safety.evaluate(
                            "el => !!(el.compareDocumentPosition("
                            "document.querySelector('#outcome'))"
                            " & Node.DOCUMENT_POSITION_FOLLOWING)"
                        ),
                    )
                    page.get_by_role("link", name="Back to the list", exact=True).focus()
                    page.keyboard.press("Enter")
                    wait_cases(page, 2)
                page.set_viewport_size({"width": 1280, "height": 900})
                page.evaluate("() => { document.documentElement.style.fontSize = '200%'; }")
                reflow(page, "queue 200% root text enlargement")
                page.locator('.item[href="#/case/ZF-4"]').click()
                page.locator("#hz-source").wait_for()
                reflow(page, "hazard case 200% root text enlargement")
                page.get_by_role("link", name="Back to the list", exact=True).click()
                wait_cases(page, 2)
                page.evaluate("() => { document.documentElement.style.fontSize = '100%'; }")

                page.get_by_role("link", name="All cases", exact=True).click()
                wait_cases(page, 3)
                check(
                    "independent all-case membership/order", ids(page) == MANIFEST["all_case_ids"]
                )
                page.locator("#f-q").fill("Pat")
                page.locator('.item[href="#/case/ZF-4"]').click()
                page.locator("#hz-source").wait_for()
                page.get_by_role("link", name="Back to the list", exact=True).click()
                wait_cases(page, 3)
                check(
                    "type-before-debounce and all-scope return",
                    page.locator("#f-q").input_value() == "Pat" and page.url.endswith("#/all"),
                )
                page.locator("#f-q").fill("no-such-home")
                page.get_by_text("No cases match these filters.", exact=False).wait_for()
                check(
                    "no-match is a search result, not a coverage statement",
                    "not a statement about scenario coverage"
                    in page.locator("li.empty").inner_text(),
                )
                page.locator("#f-sort").select_option("name")
                page.locator("#reset-queue").focus()
                page.keyboard.press("Enter")
                wait_cases(page, 2)
                check(
                    "reset exact IDs/order, own scope, urgent sort, search, focus and announcement",
                    ids(page) == role["ids"]
                    and page.url.endswith("#/")
                    and page.locator("#f-q").input_value() == ""
                    and page.locator("#f-sort").input_value() == "urgent"
                    and page.locator("#reset-queue").evaluate("el => el === document.activeElement")
                    and "My assigned cases. 2 cases"
                    in page.locator("#workspace-status").inner_text(),
                )
                page.get_by_text("Queue definitions", exact=True).click()
                check(
                    "six visible engineering definitions and unapproved priority limitation",
                    page.locator(".side details dt").count() == 11
                    and "approval with a named owner is not recorded"
                    in page.locator(".side details").inner_text(),
                )
                for queue, expected in (
                    ("new", ["ZF-1"]),
                    ("stale", ["ZF-1"]),
                    ("overdue", ["ZF-4"]),
                    ("priority", []),
                    ("unowned", []),
                ):
                    with page.expect_response(
                        lambda response: (
                            "/api/cases?" in response.url and f"queue={queue}" in response.url
                        )
                    ):
                        page.locator("#f-queue").select_option(queue)
                    wait_queue_result(page, queue, expected)
                    check(f"{queue} queue exact expected IDs", ids(page) == expected)
                page.locator("#f-queue").select_option("overdue")
                wait_queue_result(page, "overdue", ["ZF-4"])
                check(
                    "queue clock and named owner use recorded snapshot",
                    "12 elapsed hours" in page.locator(".item").inner_text()
                    and "Bea Safe" in page.locator(".item").inner_text()
                    and "2026-10-16" in page.locator(".item").inner_text(),
                )
                queue_context = page.locator(".item .work-context").text_content()
                page.locator(".item").click()
                page.get_by_role("tab", name="Blockers and safety", exact=False).click()
                page.get_by_role("heading", name="Recorded task context", exact=True).wait_for()
                check(
                    "queue case overview, blockers and history context agree",
                    page.locator(".work-context").count() == 3
                    and all(
                        text.replace("Record details (source, version, dates)", "") == queue_context
                        for text in page.locator(".work-context").all_text_contents()
                    ),
                )
                check(
                    "case tab record details are closed by default",
                    page.locator(".work-context details.work-record[open]").count() == 0
                    and page.locator(".work-context details.work-record").count() == 3,
                )
                page.get_by_text("Blocked steps and prerequisites", exact=True).click()
                check(
                    "blocked step reason owner and next action are visible",
                    "Safety review"
                    in page.locator("[aria-label='Recorded task context']").inner_text()
                    and "Named owner: Bea Safe"
                    in page.locator("[aria-label='Recorded task context']").inner_text(),
                )
                page.get_by_text("Task sources", exact=True).click()
                check(
                    "source trace belongs to selected case",
                    "Case ZF-4"
                    in page.locator("[aria-label='Recorded task context']").inner_text(),
                )
                page.get_by_role("link", name="Back to the list", exact=True).click()
                wait_cases(page, 1)
                page.locator("#reset-queue").click()
                wait_cases(page, 2)
                page.locator('.item[href="#/case/ZF-1"]').click()
                page.get_by_role("tab", name="Blockers and safety", exact=False).click()
                page.get_by_role("heading", name="Recorded task context", exact=True).wait_for()
                check(
                    "case switching refreshes reason source and clock without carryover",
                    "SYN-NEW-WORK" in (page.locator(".work-context").first.text_content() or "")
                    and "case:ZF-1/stage"
                    in (page.locator(".work-context").first.text_content() or "")
                    and "Bea Safe" not in (page.locator(".work-context").first.text_content() or ""),
                )
                page.get_by_role("link", name="Back to the list", exact=True).click()
                wait_cases(page, 2)
                page.get_by_role("link", name="All cases", exact=True).click()
                wait_cases(page, 3)
                for key, value in (
                    ("stage", "Contacting resident"),
                    ("area", "Test"),
                    ("wave", "Wave 1"),
                    ("owner", "RLO-01"),
                    ("flag", "hazard"),
                    ("queue", "overdue"),
                ):
                    page.locator(f"#f-{key}").select_option(value)
                page.locator("#f-q").fill("Pat")
                page.locator("#f-sort").select_option("name")
                page.locator("#reset-queue").click()
                wait_cases(page, 2)
                check(
                    "single reset clears every queue override and selection",
                    all(
                        page.locator(f"#f-{key}").input_value() == ""
                        for key in ("q", "stage", "area", "wave", "flag", "queue")
                    )
                    and page.locator("#f-owner").count() == 0
                    and page.locator("#f-sort").input_value() == "urgent"
                    and page.url.endswith("#/")
                    and page.locator(".work-context").count() == 2
                    and "work-queues-1; selection: none"
                    in page.locator("#workspace-status").inner_text(),
                )

                def delay_name(route: Route) -> None:
                    if "sort=name" in route.request.url:
                        held.append(route)
                    else:
                        route.continue_()

                page.route("**/api/cases?**", delay_name)
                page.locator("#f-sort").select_option("name")
                page.wait_for_timeout(100)
                check("delayed list request intercepted", len(held) == 1)
                page.locator("#reset-queue").click()
                wait_cases(page, 2)
                held[0].fulfill(json={"items": [], "total": 0})
                page.wait_for_timeout(100)
                check(
                    "late pre-reset result cannot replace restored queue", ids(page) == role["ids"]
                )
                page.unroute("**/api/cases?**", delay_name)
                held.clear()
                page.route("**/api/facets", lambda route: held.append(route), times=1)
                page.get_by_role("link", name="All cases", exact=True).click()
                page.wait_for_timeout(100)
                check("delayed obsolete route intercepted", len(held) == 1)
                page.get_by_role("link", name="Overview", exact=True).click()
                page.get_by_role("heading", name="Overview", exact=True).wait_for()
                held[0].fulfill(json=page.request.get(base + "/api/facets").json())
                page.wait_for_timeout(100)
                check(
                    "obsolete queue cannot replace newer route",
                    page.get_by_role("heading", name="Overview", exact=True).is_visible()
                    and page.locator("#nav [aria-current=page]").get_attribute("href")
                    == "#/overview",
                )
                page.get_by_role("link", name="My cases", exact=True).click()
                wait_cases(page, 2)
                page.locator('.item[href="#/case/ZF-4"]').click()
                page.locator("#hz-source").wait_for()
                page.go_back()
                wait_cases(page, 2)
                page.go_forward()
                page.locator("#hz-source").wait_for()
                check(
                    "history restores case with own-queue current link",
                    page.locator("#nav [aria-current=page]").get_attribute("href") == "#/",
                )
                page.get_by_role("link", name="Back to the list", exact=True).click()
                wait_cases(page, 2)
                page.route(
                    "**/api/cases?**",
                    lambda route: route.fulfill(
                        status=503, json={"error": "Synthetic load failure"}
                    ),
                    times=1,
                )
                page.locator("#f-sort").select_option("name")
                page.get_by_role("alert").filter(has_text="Synthetic load failure").wait_for()
                check(
                    "list failure explicitly announced",
                    "Cases unavailable" in page.locator("#workspace-status").inner_text(),
                )
                page.get_by_role("button", name="Try loading cases again").click()
                wait_cases(page, 2)
                page.locator("#reset-queue").click()
                wait_cases(page, 2)
                after = page.request.get(base + "/api/cases/ZF-4").json()
                check(
                    "navigation/filter/reset leave complete case record unchanged", before == after
                )

                def alternate_default(route: Route) -> None:
                    response = route.fetch()
                    payload = response.json()
                    payload["work_queues"]["default"]["sort"] = "name"
                    payload["work_queues"]["default"]["view"] = "all"
                    payload["work_queues"]["version"] = "synthetic-default-contract"
                    route.fulfill(response=response, json=payload)

                page.route("**/api/me", alternate_default, times=1)
                page.reload()
                wait_cases(page, 2)
                page.locator("#f-sort").select_option("urgent")
                with page.expect_response(
                    lambda response: "/api/cases?" in response.url and "sort=name" in response.url
                ):
                    page.locator("#reset-queue").click()
                wait_cases(page, 3)
                check(
                    "reset consumes server default rather than a hardcoded browser order",
                    page.locator("#f-sort").input_value() == "name"
                    and "synthetic-default-contract"
                    in page.locator("#workspace-status").inner_text()
                    and page.locator("#reset-queue").evaluate(
                        "el => el === document.activeElement"
                    ),
                )
                queue_signal_checks(page, base)
                page.route(
                    "**/api/cases?**",
                    lambda route: route.fulfill(status=401, json={"error": "Synthetic expiry"}),
                    times=1,
                )
                page.locator("#f-sort").select_option("urgent")
                page.get_by_role("heading", name="Sign in", exact=True).wait_for()
                check(
                    "expired session returns explicit sign-in, no stale queue",
                    not page.locator("#nav").is_visible() and page.locator(".item").count() == 0,
                )
                context.close()
            check(f"no uncaught JavaScript errors in shared IA checks ({errors})", not errors)
            print(
                f"Manifest {MANIFEST['version']}; Chromium {browser.version}; "
                "partial AC-034/043 only."
            )
        finally:
            browser.close()


if __name__ == "__main__":
    main(run_browser, synthetic_data)
