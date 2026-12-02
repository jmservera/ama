---
title: Issue 2710 live critique
description: One-pass critique of the plan
ms.date: 2026-12-02
---

## Execution

Critique executed once on the final-candidate plan. Verdict: Proceed with changes. All findings were applied directly.

## Findings and dispositions

* Designer suggests button toggles; the plan keeps native details. Disposition: kept details to preserve tested semantics and the resident check; overlay is bounded with scroll. Divergence recorded.
* Restoring text on failure could overwrite newly typed text. Disposition: restore before the new text separated by a blank line, as designed.
* The widget is shared with the resident chat, so the header change also reaches it. Disposition: accepted, consistent; resident tests and checks must still pass.
* The Dock toggle reuses `chat-widget-close`; an icon-only style must not apply to it. Disposition: new class `chat-widget-close-icon`.
* Source disclosure text must stay ASCII and plain. Disposition: labels use "Source N: Case record" style; content-standard test run.
* Tier: src code changes, so FULL tier applies; the coordinator runs gates and `rpi-checks.py --all` is not run here. Disposition: run targeted tests, mypy not needed (JS/CSS, tests only) and record.
* Escape: an open details panel should close first, not the dialog. Disposition: added.
