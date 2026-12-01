# Details: issue 2684 (2026-12-01)

## P3 Code

* Constant codes: `scope-changed`, `tool-like-output`, `isolation-withheld`, `action-claim`, `regulatory-output-guard`, `unsupported-number`, `unsupported-status`, `unsupported-number-and-status`.
* `ask` receipt gains `withhold_reason` only when the turn is withheld (no change to other receipts).
* `unsupported_claims(answer, cited)` stays; the caller adds the thread's case id to the support texts.
* A helper classifies unsupported tokens as number or status word without returning values.

## P4 Tests

* Restated own case id with cited `Confirmed`: kind answer.
* Another case id: withheld, code `unsupported-number`, receipt has no figure text.
* Action claim: code `action-claim`.

## P5 Validation

`python3 -m unittest` for `test_chat_panel`, `test_regulatory_output_guard`; `python3 -m mypy` and ruff in `src/core`; `src/api` chat tests.
