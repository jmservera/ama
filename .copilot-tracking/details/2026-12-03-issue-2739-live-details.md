---
title: Issue 2739 plan details
ms.date: 2026-12-03
---

# Details

## Phase 2

`complete_in`: accept `"rate-limited"`. For it, `used = {prompt_tokens: 0, completion_tokens: 0, total_tokens: 0, cached_tokens: 0, reasoning_tokens: 0}`, charge from `_charge`, and no `model != reservation["model"]` or overrun reason. The `now >= reservation["at"] + 40` guard still yields `liability-unknown`.

## Phase 3

In the `except` of `AI._request_body`, after `error.close()`, compute `outcome`: `timeout` for TimeoutError; `rate-limited` for `urllib.error.HTTPError` with `code == 429` and `str(error.url).startswith(self.endpoint)` and the request having been handed to the transport; otherwise `provider-unavailable`.

## Phase 4

Ledger tests with the existing fixtures (authorize, reserve, complete): rate-limited then reserve succeeds; after 40 seconds held; `provider-unavailable` and `timeout` still poison; report failures counted and unknown_liabilities zero. One ai.py test with a stubbed urlopen raising a 429 HTTPError then a second call that is admitted.
