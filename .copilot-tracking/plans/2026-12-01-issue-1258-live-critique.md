# Critique: issue 1258 live (2026-12-01), executed once

Verdict: proceed. The test must fault only after the link (so the record exists), target the grandparent directory by inode, assert 409 `committed_unconfirmed`, no path text in the error, one audit entry, and a sound retry. Risk: duplicating the parent test; mitigated because the grandparent is a different code path (parent walk beyond the first level). Compatible advice applied directly.
