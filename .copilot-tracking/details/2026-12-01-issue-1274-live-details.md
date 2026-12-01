---
title: Issue 1274 live plan details (2026-12-01)
---

## Phase 1: bound member extraction

* `tools/install-actionlint.py` `extract()`: `data = source.read(MAX_BYTES + 1)`; if `len(data) > MAX_BYTES` raise `InstallError("actionlint member exceeds the size limit")` before any file is created.
* `tools/test_install_actionlint.py`: archive with a member of `MAX_BYTES + 1` bytes; `extract()` raises InstallError and the destination stays empty.
