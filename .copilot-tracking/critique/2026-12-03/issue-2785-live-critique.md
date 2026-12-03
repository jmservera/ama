# Critique: issue 2785 plan (2026-12-03, executed once)

Verdict: Proceed with changes.

| # | Finding | Disposition |
|---|---|---|
| C1 | A made-up grant schedule could be read as real award values | Applied: label "Synthetic indicative value, not a grant award", schedule documented in code and note |
| C2 | Counting funding-Confirmed homes would overstate blockage | Applied: exclude Confirmed and closed cases |
| C3 | A new endpoint widens the surface | Applied: reuse `/api/stats` (already staff-gated; contractor gets 403) |
| C4 | Tile must meet WCAG/content baseline | Applied: static tile, plain wording, run a11y and content tests |
| C5 | Live value can differ from seed (N=148, assumed) | Accepted: live figure read-only, recorded as unproven if not reachable |
