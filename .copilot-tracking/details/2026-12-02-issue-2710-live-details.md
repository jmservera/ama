---
title: Issue 2710 live details
description: Phase details
ms.date: 2026-12-02
---

## P1 widget

* Header: `div.chat-widget-header` holds h2 then `div.chat-widget-toolbar[role=group][aria-label="Chat tools"]` with the intro details, optional size details and `button.chat-widget-close-icon[aria-label="Close chat"]` (SVG, aria-hidden).
* `ui.intro` stays the details element (consumers append paragraphs). Opening one panel closes the other.
* `message()` sources entries: `{ text, label, reference }`; item shows `label` and the open button; full `text` goes in a nested `details` "Full reference text". Strings still accepted.
* Escape: close open panel and focus its summary; otherwise hide the dialog.
* Add `ui.restoreDraft`-free design: chat.js owns send flow.

## P3 chat.js

* `sourceLabel(citation, index)` returns `Source N: Case record|Workflow rule|Decision rule|Regulatory reference`.
* On submit: record draft, set `input.value = ""`, clear dirty flags, then send. On failure (not denial), restore draft ahead of any new text, `ui.fail("Your question was not sent. Your text is back in the box. Please try again. Reason: ...")`, focus input.

## Evidence

Playwright against a local server for C1-C4; unit/source tests for the rest.
