# Details

Phase 1: src/core/src/zava_forward/core/sensor_consumer.py `_MSSQL_BODY` and `ensure_control_guard`; stale check uses CHARINDEX of the COLLATE text. Test in src/core/tests/test_sensor_consumer_live.py asserting the trigger SQL text.
Phase 2: src/api/src/zava_forward/api/iot_stream.py on_event retry loop; busy repeats at the last backoff until the deadline. Test in src/api/tests/test_iot_stream.py.
Phase 3: src/api/src/zava_forward/api/live_receiver.py: PROGRESS_SECONDS, HARD_GRACE_SECONDS, `_heartbeat` task, `_arm_watchdog` threading.Timer daemon calling os._exit(3) after printing `error_type=RECEIVER_HARD_DEADLINE`. Test in src/api/tests/ for live_receiver.
