---
title: Issue 2772 proof changes
date: 2026-12-03
---

Classification: focused tier. No `src/` change; documentation, screenshots and tracking only. `rpi-checks.py --all` was not run. Hosted CI was not observed (no push).

## Files changed

* `docs/reference/research/issue-2772-specialist-screens-split-2026-12-03.md`: live proof section; AC6 and the not-proven list corrected (the deployed image `b7403a68d` does contain the split).
* `docs/reference/research/screenshots/issue-2772/live/`: five live desktop screenshots.
* `docs/reference/log.md`: appended entry.
* `.copilot-tracking/`: research, plan, details, critique, changes, review and state for task `issue-2772-proof`.

## Defects found

None in `src/`. Observation: a first live case-view load took over 2 minutes in one run and 7.3 s in a later one; not isolated, no criterion covers it.

## Per-criterion table

| Criterion | Proven or unproven | Basis |
| --- | --- | --- |
| AC1 Home selection screen (grid) | Proven live and locally | Live: 20 grid cards, 0 side panels, screenshot live/02 |
| AC2 Structured single-home case view | Proven live and locally | Live: "Choose another home", "Selected home", 0 side panels, live/03 |
| AC3 Link in every case | Proven live for one sampled case; locally for the case page code path | Live click lands on the case view, live/04. Not enumerated across all 443 cases |
| AC4 Button under open case in map and list | Proven live | 50 of 50 list rows; map card shows Open home then Go to specialist view, live/01, live/05 |
| AC5 Accessibility and content-standard tests | Proven locally only | Recorded in the earlier note (#2778); not rerun here as no src changed. Person-run assistive-technology testing is out of scope for the demo |
| AC6 Screenshots | Proven live | Five live screenshots |
| AC7 No regression of chat, telemetry, isolation | Unproven live | Zero page errors and 200 responses on the live run only. Chat and isolation not exercised; App Insights query returned `BadArgumentError`. Local tests passed in #2778 |
| Map variant of the selection screen (issue title "grid or map") | Not built | The grid is the selection screen; the overview map already selects a home and links to the specialist view |
