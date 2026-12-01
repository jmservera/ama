---
title: Issue 1274 live plan (2026-12-01)
---

## Critique (single pass)

Verdict: proceed. A tighter per-member limit was rejected; reuse `MAX_BYTES` (8 MiB, the binary is 5.1 MB). No workflow change, so WORKFLOW_HASHES is unchanged. Tier: focused.

## Steps

1. `tools/install-actionlint.py`: read the member with `source.read(MAX_BYTES + 1)` and raise InstallError over the limit.
2. `tools/test_install_actionlint.py`: oversize-member regression, nothing installed.
3. Run unittest for install_actionlint and test_rpi_checks, ruff, mypy.
