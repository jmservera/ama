---
title: Issue 2736 withhold-diag details
ms.date: 2026-12-03
---

## Phase 2

In the withheld branch, collect `withhold_diagnostic = {gate, unsupported_tokens, token_classes, guard_violations, reply_chars, completion_tokens}` from values already computed (`unsupported`, the guard decision, `receipt["tokens"]`). Store it in `receipt` and append `diag=` to the existing warning line. Values are integers, enum names and booleans only.

## Phase 3

Build `ref_meta` beside `ref_hashes` and add `reference=dict(source_id, version, content_hash, authority_type)` to citations whose id is a known provision, in the reply assembled after `finish`.

## Phase 4

Tests: (a) an unsupported-status withhold records gate, count and class, and neither the token nor the reply text appears; (b) a guard withhold records category names; (c) the log line carries the diagnostic; (d) a reference citation carries typed metadata equal to the bundle's. Run core chat tests, then api chat tests, sequentially; ruff; mypy in `src/core`.
