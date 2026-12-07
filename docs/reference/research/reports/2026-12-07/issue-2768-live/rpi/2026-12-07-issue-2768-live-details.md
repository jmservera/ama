# Details: issue 2768 (2026-12-07)

* `_oversize` helper and `OVERSIZE_REASON` constant; `_due` returns False when the slot's latest task is that failed refusal and the capture is still oversize.
* `listing` sorts by state rank then not actionable; cursor unchanged.
* Tests: unchanged oversize refusal adds no failed row, short capture enqueues; actionable ready row leads release-denied one.
