---
title: Changes, issue 2697 rules-fallback grounding
date: 2026-12-02
---

Tier FULL by basis: src change. The coordinator runs the gate; `rpi-checks.py --all` was not run.

## Files

* `src/core/src/zava_forward/core/chat_panel.py`: `_ground_rules`, receipt `grounding_sources` and `grounding_store`.
* `src/api/src/zava_forward/api/web/chat.js`: footer note.
* `src/core/tests/test_reference_grounding.py`: two focused tests.
* `docs/reference/research/issue-2697-grounding-2026-12-02.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Deviations

* Reference lookup uses the topic query, not the question, after the first test run showed a question query returned no document (see research note).

## Per-criterion table

| Criterion | Status |
| --- | --- |
| C1 Rules fallbacks carry reference citations | Proven locally (tests) |
| C2 Receipt fields | Proven locally (tests) |
| C3 Footer shows them | Proven by node render only; no browser proof |
| C4 Case citations, withholds, human review kept | Proven locally (218 chat tests, refused case) |
| C5 Tests, ruff, mypy | ruff and tests pass; mypy shows 3 pre-existing errors |
| C6 Live demo popup proof | Unproven: unpushed, not deployed |
