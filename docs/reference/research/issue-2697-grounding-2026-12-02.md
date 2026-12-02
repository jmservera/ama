---
title: Issue 2697 remainder, reference citations on rules fallbacks
description: Why rules answers never opened a grounding document, the fix and the per-criterion evidence
ms.date: 2026-12-02
---

## Problem

Employee assistant rules answers (the rules-first branch, the fallback after an abstain or a regulatory-output-guard withhold, and the no-model fallback) cited only case records, decision rules and workflow rules. The grounding document popup from issue 2693 opens `reference/<id>` citations only, so those answers offered nothing to open.

## Change

* `ChatPanel._ground_rules` in `src/core/src/zava_forward/core/chat_panel.py` runs for a `workflow-only` answer with a case, a configured reference provider and a skill in `reference_grounding.TOPICS`. It asks the provider for the skill topic's bundle, converts it with `attach_snapshot`, appends the `reference/<id>` citations after the case citations and adds the reference notice.
* The query is the topic's own query rather than the question, so a rules answer always offers its topic documents. The real public corpus returns sources for every topic (existing test `test_public_corpus_scope_is_applied_before_top_k_for_every_profile`, which includes `funding-evidence` and `stock-prioritisation`).
* The receipt gains `grounding_sources` (reference ids) and `grounding_store` (id to the source document SHA-256), also set for model answers that cite references.
* `chat.js` `usageNote` shows both in the chat footer.
* Refused, withheld, consent and gap-check replies are untouched, so safety withholds and human-review boundaries stay as they were.

## Evidence

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_grounding` (src/core, 25 tests incl. 2 new) | OK |
| Chat panel, case answers, routing, memory, consumption suites (218 tests) | OK |
| `src/api` `test_accessibility_baseline`, `test_content_standard` (48 tests) | OK |
| `python3 -m ruff check` and `ruff format --line-length 100 --check` in `src/core` | pass |
| `python3 -m mypy` in `src/core` | 3 errors, identical to the baseline before the change (missing opentelemetry stub, one unused ignore) |
| Footer rendering via node on `usageNote` | prints "Grounded on reference documents: ... Content hashes: ..." |

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| C1 Rules fallbacks carry reference citations for allowed topics | Proven locally | Two subtests (rules-first and fallback after an unsupported draft) assert a `regulatory-reference` citation beside the case-record citation |
| C2 Receipt fields `grounding_sources`, `grounding_store` | Proven locally | Test asserts the id and the stored document hash; empty values when no source is held |
| C3 Footer shows them | Proven locally by a node render; no browser proof | Not run in a browser |
| C4 Case citations, safety withholds, human review kept | Proven locally | Existing 218 chat tests pass; refused reply gains no grounding |
| C5 Focused tests, ruff, mypy | Proven, mypy with 3 pre-existing errors | Table above |
| C6 Live demo proof (popup opens from a rules answer) | Unproven | The change is unpushed and undeployed; no deployment was made. Re-run after the coordinator deploys |

The web guideline source was not re-fetched for this one-line footer change.
