# Details: issue 2781 cohort

Phase 2: in `src/core/src/zava_forward/core/sensor_map.py`, when `_latest` is None call `sensor_view.consent(db, home_id, (), mssql)`; `declined` returns `fixed("consent-withheld")`, anything else stays `no-readings`.
Phase 3: add the two states to `GRANTED_STATES`.
