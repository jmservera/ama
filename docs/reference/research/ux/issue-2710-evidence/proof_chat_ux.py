"""Playwright proof for issue 2710 against the local synthetic workbench.

Run from src/api with the PYTHONPATH from the repository instructions and
PROOF_DIR set to the output directory:
  python3 -m unittest proof_chat_ux.ChatUxProof.test_proof
"""

import json
import os
import re
import time
from pathlib import Path

from test_assistant_panel_a11y_159 import AssistantPanelBrowserA11y159Tests as Base

OUT = Path(os.environ["PROOF_DIR"])


class ChatUxProof(Base):
    def test_proof(self) -> None:
        case_id = self.wb.case_id
        results: dict[str, object] = {}
        with self._open_authenticated_page() as (page, errors):
            page.goto(f"{self.base_url}/app#/case/{case_id}?tab=ai")
            page.locator("#chat-panel > summary").click()
            page.get_by_role("button", name="Open chat", exact=True).click()
            panel = page.locator("#employee-chat")
            panel.wait_for(state="visible")
            page.wait_for_function(
                "() => document.querySelector('#employee-chat form')?.getAttribute('aria-busy') === 'false'"
            )
            # C2 and C4: header controls and icon close
            header = page.evaluate(
                """() => {
                  const h = document.querySelector('#employee-chat .chat-widget-header');
                  const hr = h.getBoundingClientRect();
                  const names = [...h.querySelectorAll('summary, button')].map(e => ({
                    tag: e.tagName, text: e.textContent.trim(), label: e.getAttribute('aria-label'),
                    inHeader: h.contains(e)}));
                  const log = document.querySelector('#employee-chat .chat-widget-log').getBoundingClientRect();
                  return {names, headerBottom: hr.bottom, logTop: log.top,
                    aboutInHeader: h.contains(document.querySelector('.chat-widget-intro')),
                    sizeInHeader: h.contains(document.querySelector('.chat-widget-size'))};
                }"""
            )
            results["C2_header"] = header
            close = panel.get_by_role("button", name="Close chat", exact=True)
            page.locator("#employee-chat-title").focus()
            for _ in range(3):
                page.keyboard.press("Tab")
            results["C4_close"] = close.evaluate(
                """e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
                  return {ariaLabel: e.getAttribute('aria-label'), text: e.textContent,
                    width: r.width, height: r.height, hasSvg: !!e.querySelector('svg[aria-hidden=true]'),
                    outlineWidth: s.outlineWidth, outlineStyle: s.outlineStyle, outlineColor: s.outlineColor}; }"""
            )
            page.screenshot(path=str(OUT / "01-header-controls-close-focus.png"))
            panel.locator(".chat-widget-intro summary").click()
            panel.screenshot(path=str(OUT / "02-about-open.png"))
            panel.locator(".chat-widget-size summary").click()
            page.wait_for_timeout(300)
            results["panels_exclusive"] = page.evaluate(
                "() => [document.querySelector('.chat-widget-intro').open, document.querySelector('.chat-widget-size').open]"
            )
            panel.screenshot(path=str(OUT / "03-size-open.png"))
            page.keyboard.press("Escape")
            results["escape_closes_panel_first"] = {
                "chatStillVisible": panel.is_visible(),
                "sizeOpen": page.evaluate("() => document.querySelector('.chat-widget-size').open"),
            }
            # C3: clear on send, restore on failure
            question = page.locator("#employee-chat-question")
            question.fill("What stage is this case at?")
            ask_pattern = re.compile(r".*/api/chat/threads/.+/ask")
            state: dict[str, object] = {}

            def fail(route):
                state["value_while_waiting"] = question.input_value()
                time.sleep(0.3)
                route.fulfill(status=500, content_type="application/json", body=json.dumps({"error": "Simulated failure"}))

            page.route(ask_pattern, fail)
            question.press("Enter")
            page.locator("#employee-chat-error").wait_for(state="visible")
            results["C3_failure"] = {
                "valueWhileRequestPending": state.get("value_while_waiting"),
                "valueAfterFailure": question.input_value(),
                "alertText": page.locator("#employee-chat-error").inner_text(),
                "alertRole": page.locator("#employee-chat-error").get_attribute("role"),
                "focusId": page.evaluate("() => document.activeElement?.id"),
            }
            panel.screenshot(path=str(OUT / "04-failure-restored.png"))
            page.unroute(ask_pattern)
            seen: dict[str, object] = {}

            def slow(route):
                seen["value_while_waiting"] = question.input_value()
                time.sleep(0.3)
                response = route.fetch()
                body = response.json()
                body["citations"] = [
                    *body.get("citations", []),
                    {"id": "reference/test-doc@v1#0001", "text": "Synthetic reference passage.",
                     "source_kind": "regulatory-reference"},
                ]
                route.fulfill(response=response, body=json.dumps(body))

            page.route(ask_pattern, slow)
            question.press("Enter")
            page.wait_for_function(
                "() => document.querySelectorAll('#employee-chat [role=log] article').length >= 3"
                " && document.querySelector('#employee-chat form')?.getAttribute('aria-busy') === 'false'"
            )
            page.unroute(ask_pattern)
            results["C3_success"] = {
                "valueWhileRequestPending": seen.get("value_while_waiting"),
                "valueAfterAnswer": question.input_value(),
                "status": page.locator("#employee-chat .chat-widget-status").inner_text(),
                "focusId": page.evaluate("() => document.activeElement?.id"),
            }
            # C1: short sources
            page.locator("#employee-chat [role=log] article:last-child details summary").first.click()
            sources = page.locator("#employee-chat [role=log] article:last-child details ul").first
            results["C1_sources"] = {
                "visibleText": sources.inner_text(),
                "openButtonLabels": [b.get_attribute("aria-label") for b in sources.get_by_role("button", name=re.compile("Read saved document")).all()],
                "openButtons": sources.get_by_role("button", name=re.compile("Read saved document")).count(),
                "fullTextDisclosures": sources.locator("details").count(),
                "fullTextHiddenUntilOpened": case_id not in sources.inner_text(),
            }
            panel.screenshot(path=str(OUT / "05-short-sources.png"))
            sources.locator("details summary").first.click()
            results["C1_sources"]["fullTextAfterOpen"] = sources.locator("details p").first.inner_text()[:200]
            panel.screenshot(path=str(OUT / "06-source-full-text-open.png"))
            results["page_errors"] = errors
        (OUT / "proof-results.json").write_text(json.dumps(results, indent=2))
