---
title: Issue 2713 live details
ms.date: 2026-12-02
---

* Attributes: `zf.reference.kind` (sources, source, provision, document, search, grounding), `zf.reference.source_id`, `zf.reference.version`, `zf.reference.ordinal`, `zf.reference.results`, `zf.reference.bytes`, `zf.reference.query_chars`, `zf.reference.query.sha256`, plus existing `zf.outcome` (`ok`, `refused`, `integrity_failed`).
* Not recorded: text, title, heading path, URL, query text, provision id string.
* Errors: `KeyError` from a missing id is already mapped to `rejected` by `operation`; a snapshot integrity failure is re-raised and sets outcome `integrity_failed` first.
* No new metrics instrument.
