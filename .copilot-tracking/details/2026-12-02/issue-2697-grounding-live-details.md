---
title: Details, issue 2697 rules-fallback grounding
date: 2026-12-02
---

Tier FULL by basis: src code changes. The coordinator runs the gate; `rpi-checks.py --all` is not run here.

* P1 `chat_panel.py`: after the rules branches, when `kind == "answer"`, `model_name == "workflow-only"`, `case_id`, `self.references` and `skill in TOPICS`, call the provider, run `attach_snapshot` on `{citations: {}, unknowns: []}`, append the new `reference/<id>` keys to `cites`, add their `citation_sources` text to `sources`, and append `NOTICE` through `visible_notice`.
* P2 `finish`: `grounding_sources` is the list of cited reference ids, `grounding_store` maps each to its source `content_hash`.
* P3 `chat.js` `usageNote`: append "Grounded on: ids. Content hashes: first 12 characters of each."
