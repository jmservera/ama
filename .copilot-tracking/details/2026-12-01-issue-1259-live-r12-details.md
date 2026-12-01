# Issue 1259 live r12 details (2026-12-01)

Phase 1: edit `src/core/tests/test_ranking_publication_runner.py`; new method beside `unsearchable_parent`, listed in `scenarios`.
Phase 2: `cd src/core && PYTHONPATH=src:tests python3 -m unittest test_ranking_publication_runner test_ranking_publication -q`.
