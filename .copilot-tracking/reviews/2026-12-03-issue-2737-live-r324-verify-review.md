---
title: Review of the issue 2737 live verification
description: Single post-implementation review of the evidence note, evidence folder and records
ms.date: 2026-12-03
---

Review executed once, after implementation. Boundary assessed: the staged diff (docs, evidence folder, `.copilot-tracking` records). Independent human and hosted CI review remain required and are not claimed.

## Checks

* Links in the note resolve; no em dashes or non-ASCII characters in the note.
* Secret scan of the evidence folder and records for the test user id and password: clean. Log lines hold content-free tokens only.
* Every claim in the per-criterion table maps to a file in the evidence folder or a stated query. Two claims are weaker than their wording could suggest and are labelled so: C1 (only 2 of 100 questions asked) and C3 (limit edge not exercised).
* Staff grounding is reported as below baseline with both capture forms, not as a regression measurement.
* No source, workflow, dependency or Dockerfile change, so the focused tier applies; no `rpi-checks.py` run was made.

## Findings

* Low: the chat screenshots are scrolled to the sources, so reply text lives in the JSON; stated in the note.
* Low: the 7 failed chat spans are not attributable to this session; stated as unseparated.

## Outcome

Conformant with follow-ups (docs and evidence only). Routed follow-ups: name empty-answer sub-agents in the total-failure text once the raw reply is observable; shorten or parallelise sequential sub-agent calls to stay under the 40 s reservation window; answer-quality items SG-001, SG-002, SG-005, SG-006.
