---
title: Issue 2710 live changes
description: Changes record for employee chat UX
ms.date: 2026-12-02
---

## Status

Implemented and verified locally. Tier: FULL (src changed); the coordinator runs the full gate. `rpi-checks.py --all`
was not run.

## Files changed

* `src/api/src/zava_forward/api/web/chat-widget.js`: header toolbar (About, Size, Close), icon-only close button with
  aria-label `Close chat`, exclusive panels, two-step Escape, source entries as label, open button and nested full text.
* `src/api/src/zava_forward/api/web/chat-widget.css`: header wrap layout, close icon and focus ring, source styles.
* `src/api/src/zava_forward/api/web/chat.js`: `sourceKind`, `sourceLine`, `sourceLabel`; clear on send; restore and
  alert on failure.
* Tests updated: `test_chat_origin_badge_a11y`, `test_alert_chat_citation_source_attribution_215`,
  `test_alert_chat_plain_language_noncolour_215`, `test_home_chat_regulatory_keyboard_provenance`,
  `test_alert_chat_escape_disclosure_semantics`, `test_alert_chat_end_to_end_stabilization_215`,
  `test_chat_consent_boundary`, `test_case_journey`, `test_assistant_panel_a11y_159`, `test_chat_widget_focus` (new test).
* Docs: `docs/reference/research/issue-2710-chat-ux-2026-12-02.md`, evidence under
  `docs/reference/research/ux/issue-2710-evidence/`, index and log entries.

## Divergences

* About and Size stay native `details` (designer proposed button and panel toggles) to keep the keyboard and
  accessibility-tree contract.
* The resident assistant shares the widget, so it gets the same header and close button.
* No explicit focus call after a failed send; focus already stays in the textbox and a focus-theft test forbids it.
* `src/core/chat_panel.py` unchanged (no DOM).

## Per-criterion table

| Id | Criterion | Result |
| --- | --- | --- |
| C1 | Short sources, open button, full detail in disclosure | Proven locally (Playwright) |
| C2 | About and Size in header | Proven locally |
| C3 | Clear on send, restore and alert on failure | Proven locally |
| C4 | Icon close, aria-label, visible focus | Proven locally |
| C5 | WCAG baseline and content standard | Proven locally (both tests pass) |
| C6 | Tests updated | Proven locally (242 api, 77 core tests) |
| Live | Change visible on live Azure demo apps | Unproven: needs a new image and revision, not authorised for this task |
| AT | Person-run assistive-technology testing | Out of scope for the demo (owner decision) |

## Validation

Targeted tests pass (see the research note). The full api suite was not completed (exceeds the 25 minute budget);
web-design-guidelines source fetch and review was not performed.
