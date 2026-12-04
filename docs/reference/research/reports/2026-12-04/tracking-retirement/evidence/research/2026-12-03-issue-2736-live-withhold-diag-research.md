---
title: Issue 2736 withhold diagnostic and typed citation metadata research
ms.date: 2026-12-03
---

Refs #2736. Research disposition: executed. Planning Readiness: Ready.

## Evidence

* `chat_panel.py` (`ChatPanel.ask`) sets `receipt["withhold_reason"]` to one of `scope-changed`, `tool-like-output`, `reference-contract`, `isolation-withheld`, `action-claim`, `regulatory-output-guard`, `unsupported-number`, `unsupported-status` or `unsupported-number-and-status`, and logs `chat-withheld skill= reason= gate= scope= match_len= field=`. The gate fields are filled only for the isolation check; for the other reasons they print `-`.
* `unsupported_reason` keeps only the token classes. The count of unsupported tokens and the guard's violation categories are computed (`unsupported`, `GuardDecision.violations`) and then dropped, so an intermittent `unsupported-status` or `regulatory-output-guard` withhold on SG-005 (`run_staff_grounding.py`) cannot be told apart from a systematic one: one status token versus many, and which of the fixed guard categories fired.
* `GuardDecision.violations` is a tuple of fixed category names; `reasons` is free text and is not retained.
* Citations built by `ChatPanel._reply` carry `id`, `text`, `source_kind`. For regulatory references the text is the canonical JSON of the source (hash, authority, version) and `ref_hashes` already holds `content_hash` per citation id. The staff-grounding baseline carries the same fields as separate `reference_metadata`, so a typed block on the live citation lets the eval compare like for like without parsing text.
* Live revision `ca-cutover-test-demo-api--0000321` (image `9f3102789`) is the current head of `main`, so the logged line on live carries the older format.

## Design

1. Add a content-free `withhold_diagnostic` to the receipt (shown as `consumption.withhold_diagnostic`) and to the `chat-withheld` log line: gate name, unsupported-token count, token classes, guard violation categories, reply character count, model completion tokens. No reply text, question, token value or resident data.
2. Add `reference` (version, content_hash, authority_type, source_id) to each `regulatory-reference` citation when the bundle holds that provision.
3. No change to `unsupported_claims`, isolation checks, `ai_prompts.py`.

## Planning readiness

Ready. Live baseline checks are limited to the revision listing; this change is not deployed by the worker, so live proof of the new fields is unproven.
