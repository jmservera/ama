# Plan: issue 1204 live (2026-12-01)

1. Change `streak = 0 if acted else streak + 1` so only ticks with pending work and no action extend the streak.
2. Add test: two empty idle ticks then a launching tick yields no violations.
3. Run tools tests for check-tick-log and ruff; record changes and criterion table; review; commit.

Details: .copilot-tracking/details/2026-12-01-issue-1204-live-details.md
