---
title: Plan, issue 2784 live (2026-12-08)
---

1. Research note under docs/reference/research/2026-12-08-issue-2784-live.md with run output, per-criterion table.
2. Checker: `check_law_answer` adds `provider <outcome>` and `hold <code>` to the detail when the call was not a returned model answer.
3. Test: one case in `LawAnswerTests` for a spend-held fallback.
4. Run `python3 -m unittest` for scripts/demo tests, ruff check and format check on the two files; update index and log.
5. Tier: focused (no src change). Single review, single commit.
