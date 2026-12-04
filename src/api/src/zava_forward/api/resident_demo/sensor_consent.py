"""Resident sensor monitoring consent for the synthetic showcase (issue 2192).

The resident page never writes SQL itself. A consent change goes through the trusted
SensorConsumer seam, which rewrites the home's controls, the index marker and an audit row
together. The notice text is the issue 151 notice; withdrawing never touches repairs, the
tenancy or safety duties.
"""

import time
from collections.abc import Mapping
from typing import Protocol

from zava_forward.core.sensor_consumer import ConsumerError, SensorConsumer
from zava_forward.core.sensor_sql import SensorMssqlConnector
from zava_forward.core.telemetry_consent import NOTICE

ACTOR = "resident-showcase"
LABEL = "Share my home sensor readings with Zava North Homes staff"
STATE_TEXT = {
    "granted": "Staff can see your readings.",
    "declined": "Staff cannot see your readings. New readings are not stored for your home.",
    "unknown": "No choice is recorded yet. Staff cannot see your readings.",
}
ERROR_TEXT = "We could not save your choice. Try again, or ask your housing officer to record it."
BUSY_TEXT = (
    "We are busy saving other changes. Wait a moment and try again,"
    " or ask your housing officer to record it."
)
LOCK_BUSY = "SENSOR_WRITE_LOCK_BUSY"
ATTEMPTS = 3
PAUSE_SECONDS = 0.5


class ConsentPort(Protocol):
    def state(self, home_id: str) -> str: ...

    def set(self, home_id: str, granted: bool) -> str: ...


class SensorConsentPort:
    def __init__(self, consumer: SensorConsumer) -> None:
        self.consumer = consumer

    def state(self, home_id: str) -> str:
        return self.consumer.home_consent(home_id)

    def set(self, home_id: str, granted: bool) -> str:
        self.consumer.set_home_consent(home_id, "granted" if granted else "declined", ACTOR)
        return self.consumer.home_consent(home_id)


def port_from_env(env: Mapping[str, str]) -> ConsentPort | None:
    """Opt-in: a dedicated sensor-writing SQL principal, never the read-only showcase one."""
    if env.get("ZF_DEMO_SENSOR_CONSENT") != "1":
        return None
    prefix = "ZF_DEMO_SENSOR_CONSENT_SQL_"
    sql = {"ZF_SQL_" + k[len(prefix) :]: v for k, v in env.items() if k.startswith(prefix)}
    return SensorConsentPort(SensorConsumer(SensorMssqlConnector(sql)))


def is_busy(error: BaseException) -> bool:
    return bool(error.args) and error.args[0] == LOCK_BUSY


def apply(port: ConsentPort, home_id: str, case_id: str, granted: bool) -> None:
    """Change the resident's sensor home, then the case-id home the employee view reads.

    The employee sensor view keys readings by case id, so the choice must reach that home
    too; a case without controls under its own id is skipped. Setting the same choice again
    changes nothing, so a write-lock timeout is retried a few times before it is reported."""
    for attempt in range(ATTEMPTS):
        try:
            port.set(home_id, granted)
            if case_id != home_id:
                try:
                    port.set(case_id, granted)
                except ValueError:
                    pass
            return
        except Exception as error:
            if not is_busy(error) or attempt == ATTEMPTS - 1:
                raise
            time.sleep(PAUSE_SECONDS)


def card(port: ConsentPort | None, home_id: str | None) -> dict[str, object]:
    """The resident-facing consent card; fails closed to unavailable."""
    base: dict[str, object] = {"notice": dict(NOTICE), "label": LABEL}
    if port is None or not home_id:
        return {**base, "available": False}
    try:
        state = port.state(home_id)
    except (ConsumerError, ValueError):
        return {**base, "available": False}
    return {**base, "available": True, "state": state, "status": STATE_TEXT[state]}
