<!-- markdownlint-disable-file -->
---
description: Implementation evidence for employee chat reference navigation
ms.date: 2026-12-08
---

# RPI Changes: Chat law references

## Metadata

Navigation copy: repository links are rebased for this location. The
[unchanged original](chat-law-references-changes.original.txt) retains its
original bytes and path context; the preservation manifest records both hashes.

* Task ID: `chat-law-references`
* Related plan: [.copilot-tracking/plans/2026-12-08/chat-law-references-plan.md](../../plans/2026-12-08/chat-law-references-plan.md)
* Date: 2026-12-08

## Execution Status

* Status: Complete for the full local implementation plan.
* Declared scope: full plan, `P01-T01`.
* Completed markers: `P01`, `P01-T01`.
* Remaining markers: none.

## Execution Summary

Persistent navigation now opens the existing viewer without depending on
answer citations. Standard critique Complete/Pass; focused validation tier.

## Completed Work

### Persistent reference navigation without losing chat

* Related task: `P01-T01`.
* Files:
  * [src/api/src/zava_forward/api/web/chat.js](../../../../../../../../../src/api/src/zava_forward/api/web/chat.js)
  * [src/api/tests/test_chat_widget_focus.py](../../../../../../../../../src/api/tests/test_chat_widget_focus.py)
  * [src/api/tests/test_assistant_panel_a11y_159.py](../../../../../../../../../src/api/tests/test_assistant_panel_a11y_159.py)
  * [src/api/README.md](../../../../../../../../../src/api/README.md)
* Behavior: native button-styled navigation above the question box opens
  `/law.html` separately, retains the draft and conversation, and persists
  regardless of storage admission or reply citations. Specific saved-document
  reader behavior and server permissions are unchanged.
* Validation: 81 focused tests pass, including all three Chromium tests.
  The new Node test first failed on the unchanged UI with zero reference links.

## Implementation-Time Plan Updates

None.

## Business Alignment

* None. Navigation preserves the cited plain-language, source-checking and
  keyboard requirements; no change to approvals or legal applicability.

## Validation Record

| Check | Status | Evidence or reason |
| --- | --- | --- |
| New Node regression before source fix | Failed, expected | One persistent reference control: actual 0, expected 1 |
| First combined run | Failed | 81 tests; new Chromium test used programmatic focus after pointer activation, so focus-visible was absent |
| First ruff/mypy | Failed | One long test line; missing dictionary annotation, fixed |
| Corrected focused suite | Passed | 81 tests, 8.826 seconds, no skips |
| Node syntax | Passed | `node --check src/api/src/zava_forward/api/web/chat.js` |
| Ruff check and format | Passed | Both modified test modules |
| API mypy | Passed | 399 files; bare `python3 -m mypy` inside API with core/agents source paths |
| Whitespace | Passed | `git diff --check` |
| Hosted CI, independent exact-head review, live deployment | Not run | No remote publication approval; local review follows |

Focused command from repository root:

```bash
PYTHONPATH=src/api/src:src/api/tests:src/core/src:src/core/tests:src/agents/src:src/agents/tests python3 -m unittest test_chat_widget_focus test_grounding_reader test_assistant_panel_a11y_159 test_chat_panel.AttributionRenderTests test_accessibility_baseline test_content_standard -q
```

The Chromium regression opens the actual shipped viewer with constructed
source/provision API fixtures, reads a provision, checks no opener, tests
1280x900 and 390x844 visibility and keyboard focus, and retains the original
draft and blank conversation. The other existing browser tests exercise real
local synthetic chat APIs. No paid inference or deployment.

## Pre-Review Reconciliation

Plan checklist and completed-work entries are current. All planned local
checks passed. Business-source requirements are unchanged. Ready for local
Review; independent/hosted/human release gates remain unproven.

The local Review later completed with a Conformant local outcome and no
findings. The owner supplied pre-commit approval. Independent exact-head,
hosted and live evidence remain unproven; those are not substituted by the
local review or owner reply.

## Blockers

None for local work. No push/deployment approval; hosted CI unobserved.

## Remaining Work

None in the local implementation plan.

## Follow-Up Items

Better regulatory retrieval is outside this navigation fix.

## Return-to-Caller State

Full plan implemented and validated. The owner requested a pause before any
commit to review the changes. No commit, push or deployment has been performed
for this fix. On 2026-12-08 the owner replied "good, go ahead", authorizing
resumption and the commit. The automatic parent proceeds to local Review.
No push or deployment approval is inferred.

Local Review is now Complete/Conformant for the planned navigation scope.
The parent will preserve the original RPI records and their hashes before the
approved commit, then request explicit permission for any push.
