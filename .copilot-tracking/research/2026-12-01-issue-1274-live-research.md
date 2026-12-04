---
title: Issue 1274 live research (2026-12-01)
---

## Disposition

Executed. Unticked criteria: 1 (exact endpoints) and 4 (real checksum verification, hosted CI). Main already has bounded retrieval (#1275), HTTPException retry and the pinned digests.

## Live evidence (no secrets, nothing executed)

* `install()` against the real official browser URL: checksums file and archive both "verified from github.com on attempt 1"; a 5132440-byte binary was written to a temporary directory and not run.
* Official release asset API only (browser source filtered out): archive "verified from api.github.com on attempt 1", 2080472 bytes, matching the pinned size and SHA-256.

## Remaining code gap

`extract()` calls `source.read()` with no bound after the digest check. The digest pins the archive, but the installer caps every other read with `MAX_BYTES`; decompression is the one unbounded read. A member inflating beyond the limit should raise InstallError and leave nothing behind.

## Planning readiness

Ready. Smallest change: cap the member read at `MAX_BYTES` in `extract()`; regression with an oversize member.
