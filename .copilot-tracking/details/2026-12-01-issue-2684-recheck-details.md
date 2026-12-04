# Issue 2684 recheck phase details (2026-12-01)

## Phase 1

`OTHER_CASE = re.compile(r"\bZF-\d+(?:-\d+)*\b", re.I)`. `answer()` upper-cases both sides, so the thread's own full id in the question is not "other". `ZF-2025-0030`, `ZF-2` and `ZF-2025-0029-1` stay other.

## Phase 2

Tests assert: rules answer kind `answer` with citations for the own full id; other-case redirect for a different full id; a ChatPanel turn whose model reply states route and status but cites only blocker sources is not shown as generative and gets the cited rules answer (`decision-rules-fallback`), with the receipt's `withhold_reason` kept.

## Phase 3

In `src/core`: targeted `unittest` modules, `python3 -m mypy`, `python3 -m ruff check`, `ruff format --isolated --line-length 100 --check` on changed files.
