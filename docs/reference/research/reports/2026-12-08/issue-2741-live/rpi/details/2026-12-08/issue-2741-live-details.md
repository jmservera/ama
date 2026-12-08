# Details: issue 2741 live

Phase 1: marker `[[C: A; B]]` -> `C: A`, `C: B` when each resolves; single-source unprefixed form keeps no prefix.
Phase 2: append "Put one label in each pair of brackets; never join labels with semicolons." to the rule.
Phase 3: tests in `src/core/tests/test_ai_tasks*.py` (existing file), live-shape strings.
