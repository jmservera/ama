# Plan: issue 2741 live briefing citations

1. [ ] Add `expand_marker` to `src/core/.../ai_tasks.py` and use it in `analyse`.
2. [ ] Amend `CITATION_RULE` to require one label per bracket.
3. [ ] Add regression tests in `src/core/tests` (analyse split, briefing_items citations, unresolved stays for bad part).
4. [ ] Run targeted core tests, mypy, ruff; record changes and review; commit.

Tier: FULL (src changed); the coordinator runs gates, `rpi-checks.py --all` is not run here.
