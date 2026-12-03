<!-- markdownlint-disable-file -->
# Review: issue 2783 demo baseline reset

Execution: one self-review by the worker after implementation (no independent reviewer). Boundary: the files in the [changes record](../changes/2026-12-03-issue-2783-live-changes.md).

Outcome: conformant for the claims made; criteria the API cannot reach are reported unproven, not satisfied.

Checks: tests, ruff and mypy pass; the live run was read-only; no secrets appear in the report (unit-tested and grep of the live output); writes are limited to the proposal review route behind an allowlist guard.

Routed follow-ups:

1. Store-backed companion for documents, owner, resident choice and consent expiry.
2. Re-run the live dry run and `--check` after the coordinator's `--apply`.
3. Wire the wow read model once #2785 lands.
