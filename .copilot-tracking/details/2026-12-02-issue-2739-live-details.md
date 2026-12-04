# Issue 2739 details

## Phase 2

* `telemetry.py`: constant `MAX_SPAN_ATTRIBUTES = 64`; `init` uses it. Largest observed chat span is well below 64 keys; the cap stays bounded.
* `model_call`: skip a `none` write on any node whose recorded kind is already not none.

## Phase 3

* `tests/telemetry_support.py`: fixture applies the production limit so every telemetry test runs under it.
* `tests/test_chat_panel.py`: a general turn with model, tokens and `ZF_TRACE_CONTENT=1` keeps agent name/id/operation/model/conversation on both agent spans, `zf.model.kind` stays `generative`, attribute count within the cap.
* `tests/test_telemetry.py`: a rule reply after a model call keeps the kind; production limit equals the constant.
* Commands: targeted unittest in `src/core`, `ruff check`, `ruff format --check`, `mypy`.

## Phase 4

Live cannot show the fix without a deploy of merged code; record as unproven and give the exact post-merge KQL.
