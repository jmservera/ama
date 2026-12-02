---
title: Issue 2713 live research
ms.date: 2026-12-02
---

Refs #2713. Research disposition: executed. Planning Readiness: Ready.

## Live evidence (workspace log-cutover-test, resource group ama, queried 2026-12-02)

* Conversation `CT-2c0189a6fa5a4fb4` appears on two `invoke_agent employee-assistant` spans (14:37:19Z and 14:42:15Z) in `AppDependencies`. `AppTraces` and `AppRequests` hold nothing with that id.
* First turn (operation `117444aed4...`): only the `POST` server request and the `invoke_agent` span. Origin `decision_rule`, model kind `rule`, provider `not-called`. No child span at all: no `db.transaction`, `chat` or `invoke_workflow`.
* Second turn (operation `15fcb5f6...`): `invoke_workflow funding-evidence`, a `chat` span and five `db.transaction` spans (`microsoft.sql_server`).
* No span, trace or event in two days names a law store, provision, grounding or document read. `AppRequests` names are bare `GET`/`POST`, so the 15,170 GETs of the last day cannot be split into document or provision reads.
* No span carries `db.collection.names` in the deployed revision.

## Causes found in code

* `db.transaction` is emitted only by `AssistantService.transaction` (`assistants.py`), so only assistant-task writes create it. A rule-only chat answer reads case data through `SqlStore` and creates none. The first turn correctly showed none; the gap is that no read span exists at all.
* `LawStore` (`lawstore.py`) runs on its own `MssqlDb` or `SqliteDb` handle, so its reads never reach `mssqlstore._Conn._run` and never call `telemetry.record_sql`. `search`, `provision`, `document` (blob read plus hash check), `source` and `sources` emit nothing.
* `ReferenceGrounding.__call__` (`reference_grounding.py`) calls `law.search` and `law.provision` and records nothing. `chat_panel` attaches references with no span.
* Server `/api/law/*` routes (`server.py`, around line 1570) return before any telemetry; the document route also has refusal (403), integrity (409) and read-failure (503) branches that leave no trace.
* The popup open is a browser GET to `/api/law/provisions/<id>` or `/api/law/documents/<id>`; only the server side can be observed.

## Overlap with #2708 (worktree issue-2708-live-20261202T141114Z, uncommitted)

#2708 adds `zf.db.rows_read`, `db.collection.names` merging, question hash and length, and the `agent_call` record, in `telemetry.py`, `chat_panel.py`, `assistants.py`, `mssqlstore.py` and `diagnostic_logging.py`. This work adds a separate `reference.read` operation and keys with a `zf.reference.*` prefix, touches `lawstore.py`, `reference_grounding.py` and the `/api/law/documents` refusal branch, and numbers its gap rows G11 onward.

## Redaction constraints

Spans take closed vocabularies only (`_ANNOTATIONS`). Provision ids contain `@` and `#`, which the id pattern rejects, so source id, version and ordinal are written as separate fields. No text, title, query text or URL is recorded; a search records length and SHA-256 only.
