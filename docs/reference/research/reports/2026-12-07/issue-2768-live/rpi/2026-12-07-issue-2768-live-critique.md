# Critique: issue 2768 (2026-12-07)

Executed once, verdict: proceed. Risks checked: the sort key is stable within a page so the cursor (last SQL row) is untouched; the guard only suppresses a changed-signature rescan when the held task is the exact oversize refusal, and re-enqueues when the capture shrinks (tested). Rejected: deleting historic failed rows (append-only history, no live writes authorised). Out of scope: deploy.
