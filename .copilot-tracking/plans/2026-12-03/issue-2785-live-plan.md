# Plan: issue 2785 (2026-12-03)

Tier: FULL basis, src code changes (no rpi-checks --all here; coordinator runs gates).

1. [ ] Add `grant_blocked` and the synthetic schedule to `src/core/.../insights.py`; include in `stats()`.
2. [ ] Add static Overview tile in `src/api/.../web/app.js` showing X, N and the synthetic label.
3. [ ] Add tests (core insights; ZF-2025-0031 included, determinism, Confirmed excluded) and a stats API assertion.
4. [ ] Run core insights tests, api tests touched, mypy, ruff, a11y and content tests.
5. [ ] Read-only live check, research note in docs/reference/research/, log and index entries.
