# Details

* `chat_panel.py`: `REFERENCE_REPLY_INSTRUCTIONS`, `citation_hint`, `parse_reference_reply` returning `ReferenceReply`, `_repair`, the typed flow in `_ask`, `CALLS_PER_REQUEST`.
* `chat_demo_meter.py`: authority `max_calls` 2.
* `server.py`: status limits `calls_per_request` and `retries: 1`.
* `chat.js`: the limits note names the repair retry.
* Tests: `test_reference_grounding.py`, `test_chat_demo_meter.py`, `test_chat_panel.py`, `test_chat_widget_focus.py`, `test_cross_epic_stabilization_journey.py`.
