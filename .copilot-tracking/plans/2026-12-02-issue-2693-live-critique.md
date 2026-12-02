---
title: Issue 2693 live final-candidate critique
description: One critique of the plan, with direct dispositions
ms.date: 2026-12-02
---

## Execution

One critique, run once on the final-candidate plan by a rubber-duck agent. Verdict: Proceed with changes. Not repeated.

## Findings and dispositions

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| 1 | Blocking | U3: serving every saved document without source-owner confirmation | Applied in part. The route serves only sources that ReferenceGrounding already permits (union of the `TOPICS` allowlist, exported as `DISPLAYABLE_SOURCES`); other sources get 403 with a plain message. Same role scope as the excerpt route. Source-owner confirmation itself stays UNPROVEN and is stated in the changes record. |
| 2 | Blocking | Line offsets do not prove rendered-node mapping | Applied. The renderer tags every block with its source line range; the marker appears only when a block overlaps the verified range and the cited heading or first line is at its start; otherwise the Limited state names the problem. Tests cover frontmatter, fenced code and multi-line blocks. |
| 3 | Blocking | Any https link and unvalidated `official_url` | Applied. Links and `official_url` must be https on the hosts ReferenceGrounding allows; others stay as text. Tests use malicious URLs. |
| 4 | Non-blocking | chat `externalFocus` scrolls the page when the dialog takes focus | Applied. The handler ignores focus inside `.grounding-reader`; focus-return test in the browser check. |
| 5 | Non-blocking | `reference/status` is not a provision | Applied. Only ids matching `reference/<source>@v<n>#<ordinal>` become buttons. |
