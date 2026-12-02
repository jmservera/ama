---
title: Issue 2710 live research
description: Research for employee chat UX changes (short sources, header controls, clear on send, icon close)
ms.date: 2026-12-02
---

## Status

Research disposition: executed. Planning Readiness: Ready.

## Task

Issue #2710 (REST read, GraphQL was rate limited) lists four owner requests and tests. It has no tickable checklist, so the criteria below are the issue text, numbered.

* C1 Shorter Sources list: short label plus the open-document button, no extra detail.
* C2 About this chat and Chat size in the chat window header.
* C3 Question textbox cleared as soon as the question is sent.
* C4 Close chat replaced by an icon button that keeps an accessible name.
* C5 UX/UI review first; keep WCAG baseline, content standard, focus management, reduced motion.
* C6 Tests: accessibility baseline, content standard, chat panel.

## Evidence

* The shared widget is `src/api/src/zava_forward/api/web/chat-widget.js` and `chat-widget.css`. Employee consumer `web/chat.js` (open(), lines 120-230); resident consumer `resident_demo/web/assistant.js` uses the same widget.
* `chat_panel.py` in `src/core` holds server side panel logic and has no DOM; the issue's UI items live in the web files only. No `src/core` change is needed.
* Current Sources item text is `[Kind] id: text` from `sourceLine()` in chat.js, followed by the `GroundingReader.button` ("Read saved document", aria-label `Read saved document for <id>`).
* Current submit clears the textbox only after the answer arrives, and only if the text is unchanged (`input.value === draft`).
* Close is a text button with class `chat-widget-close`, which the Dock toggle also reuses.
* About and Chat size are native `details` elements placed under the header; the resident browser check sets `.chat-widget-intro` `open` directly.
* Tests that pin the old shapes: `test_chat_origin_badge_a11y.py`, `test_alert_chat_citation_source_attribution_215.py`, `test_alert_chat_plain_language_noncolour_215.py`, `test_home_chat_regulatory_keyboard_provenance.py`, `test_assistant_panel_a11y_159.py` (tab order and Close text), and browser checks under `src/api/checks/` that find the button by role name (still valid).

## UX/UI design (agent hve-core-all:ux-ui-designer, 2026-12-02)

* Header toolbar order: title, About, Size (employee only), Close.
* Source label `Source N: <kind>` with the existing open button; full original text only in a nested "Full reference text" disclosure.
* Clear on send; on failure restore the text (before any newly typed text), alert "Your question was not sent. Your text is back in the box. Please try again.", focus the textbox.
* Close: 32 px icon button, `aria-label="Close chat"`, aria-hidden SVG, focus ring, reduced motion.
* The designer suggested button-plus-panel toggles. The plan keeps native `details` (opened state, `.open`, resident check and tests stay valid) and renders the panel as a bounded overlay under the header. Recorded as a deliberate divergence.
* Owner scope: desktop only, synthetic demo.

## Live proof options

* The demo apps (`ca-cutover-test-demo-api`, `ca-resident-demo`) serve a built image. Showing the change live needs a new image and revision, which is a deployment change not required by the goal. Proof will use a local server with Playwright; live is stated as unproven.

## Planning Readiness

Ready.
