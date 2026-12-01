# Research r8: live re-measure on revision 0000279

Goal: re-measure GET /api/assistants/proposals live (six Playwright calls, Programme Manager test user) and read App Insights `listing.views.*` stage timings. If over 10 s, name the hot function from the spans and fix it with a regression test. Synthetic desktop demo; no sensor_consumer.py change; no meter event field.

Disposition: executed (new live evidence needed). Planning Readiness: Ready (method known from r2 to r7 notes; target revision 0000279, image 7538fecf3).

Evidence note (written during implement): docs/reference/research/issue-2599-live-remeasure-0000279-2026-12-01.md

## Findings

* Revision 0000279 live (latest = latest ready, 100 percent traffic). Six calls 2.10 to 2.45 s, all 200; under 10 s.
* `listing.views.visibility` is 1.31 s of about 1.91 s per listing (69 percent); other stages under 0.3 s.
* rai-metrics still blocked, persisted 13,664 (was 16,307); no cap or prune change allowed.
* Planning Readiness: Ready. No source change needed because the limit is met.
