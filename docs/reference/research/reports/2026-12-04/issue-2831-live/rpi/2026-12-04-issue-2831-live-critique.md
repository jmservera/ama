---
title: Critique of the issue 2831 plan (single pass)
date: 2026-12-04
---

Execution: one pass over the final candidate plan, by the worker. Verdict: proceed with amendments applied directly.

| # | Finding | Disposition |
| --- | --- | --- |
| 1 | Existing browser checks assert exact `N homes shown` text; a reworded count would break them. | Applied: the exact text stays when the view holds every selected home; the label is added only otherwise. |
| 2 | Spreading markers changes coordinates and misleads at full zoom. | Applied: use a picker, not offsets. |
| 3 | A live browser check cannot pass before deployment; claiming proof would be false. | Applied: the baseline check reports FAIL/BLOCKED honestly against the deployed image; source tests prove the change; changes record marks live criteria unproven until deployed. |
| 4 | Do not change the `coordinator` map text (already labelled). | Accepted: coordinator path untouched. |
| 5 | The picker must be keyboard reachable and keep the home card flow (sensors). | Applied: native buttons in a labelled list; choosing one calls `showHome`; Escape closes it. |
