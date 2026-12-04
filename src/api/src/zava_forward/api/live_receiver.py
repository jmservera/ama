"""Bounded host entry for the live synthetic receiver (issue 110 hosting glue for stage 2).

`python -m zava_forward.api.live_receiver --control-file F` reads the same control document as the
simulator, binds exactly that cohort (at most 500 homes, the `HubReceiver` limit) and runs one
finite receive window into the retained store, then exits. It starts nothing by itself: a manual
job trigger, an owner-verified routed Event Hub (`ZF_SIM_ROUTING_READY=1`) and an unexpired,
enabled control document are all required. It makes no model call and has no resident action.
"""

import argparse
import asyncio
import os
import sys
import threading
import time
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

from zava_forward.core.container_hardening import (
    ContainerHardeningError,
    enforce_from_env,
    prepare_private_scratch,
)
from zava_forward.core.diagnostic_logging import install_diagnostic_redaction
from zava_forward.core.synthetic import sensor_identity
from zava_forward.core.synthetic.sensor_stream import StreamError

from . import build_info, live_control
from .iot_stream import Activation, Binding, HubReceiver
from .sensor_ingestion import SensorIngestion


def bindings(control: live_control.Control) -> tuple[Binding, ...]:
    """One `SYN-` device per cohort home, the same identity the simulator sends with."""
    result = []
    for home in control.homes:
        sensor = sensor_identity.sensor_key(home)
        result.append(Binding("SYN-" + sensor, sensor, home))
    return tuple(result)


def activation(env: Mapping[str, str], control: live_control.Control) -> Activation:
    hostname = env.get("ZF_SIM_HUB_HOSTNAME", "")
    namespace = "eh-" + hostname.removesuffix(".azure-devices.net") + ".servicebus.windows.net"
    return Activation(
        hub_hostname=hostname,
        eventhub_namespace=namespace,
        approval_reference=control.approval_reference,
        routing_ready=env.get("ZF_SIM_ROUTING_READY") == "1",
        managed_identity_client_id=env.get("ZF_SIM_CLIENT_ID") or None,
    )


POLL_SECONDS = 2.0
PROGRESS_SECONDS = 60.0
HARD_GRACE_SECONDS = 60.0
HARD_DEADLINE_EXIT = 3


def arm_watchdog(
    seconds: float, grace: float = HARD_GRACE_SECONDS, exit_now: Callable[[int], object] = os._exit
) -> threading.Timer:
    """Exit after the window plus grace even when a SQL thread is stuck in the driver.

    A write cannot be cancelled once it is in a worker thread, and `asyncio.run` waits for that
    thread, so without this a stuck write holds the job silent until the platform timeout.
    """

    def expire() -> None:
        print("error_type=RECEIVER_HARD_DEADLINE", file=sys.stderr, flush=True)
        exit_now(HARD_DEADLINE_EXIT)

    timer = threading.Timer(seconds + grace, expire)
    timer.daemon = True
    timer.start()
    return timer


async def _heartbeat(receiver: HubReceiver, started: float, every: float) -> None:
    while True:
        await asyncio.sleep(every)
        print(
            f"progress elapsed={int(time.monotonic() - started)}s"
            f" receipts={getattr(receiver, 'receipt_count', 0)}"
            f" sql_retries={getattr(receiver, 'sql_retries', 0)}",
            file=sys.stderr,
            flush=True,
        )


def window_seconds(control: live_control.Control, seconds: float, now: datetime) -> float:
    """The finite window, or a refusal; a remainder under one second is never rounded up."""
    if live_control.decide(control, now) != live_control.SEND:
        raise StreamError("CONTROL_NOT_SENDING")
    window = min(seconds, (control.expires_at - now).total_seconds())
    if window < 1.0:
        raise StreamError("CONTROL_NOT_SENDING")
    return window


def persistence(env: Mapping[str, str]) -> object:
    """Sensor-only SQL for ZF_STORE=mssql (no application-store schema, seed or queue set-up)."""
    if (env.get("ZF_STORE") or "").lower() == "mssql":
        from zava_forward.core.sensor_sql import SensorMssqlConnector

        return SensorMssqlConnector(env)
    from zava_forward.core.factory import open_store

    return open_store(env)


async def _watch(
    control: live_control.Control,
    reload: Callable[[], live_control.Control],
    clock: Callable[[], datetime],
    stop: asyncio.Event,
    poll: float,
) -> None:
    """Stop the receiver when the control stops, expires, changes cohort or is unreadable."""
    while not stop.is_set():
        try:
            current = reload()
            keep = current.homes == control.homes and (
                live_control.decide(current, clock()) == live_control.SEND
            )
        except StreamError:
            keep = False
        if not keep:
            stop.set()
            return
        wait = min(poll, max(0.0, (control.expires_at - clock()).total_seconds()))
        await asyncio.sleep(wait)


async def run_window(
    control: live_control.Control,
    env: Mapping[str, str],
    ingestion: SensorIngestion,
    seconds: float,
    events: int,
    now: datetime,
    receiver_type: type[HubReceiver] = HubReceiver,
    reload: Callable[[], live_control.Control] | None = None,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    poll: float = POLL_SECONDS,
    progress: float = PROGRESS_SECONDS,
) -> int:
    """One receive window; refuses unless the control is enabled and unexpired. Returns receipts.

    The window never outlives the expiry and is stopped as soon as `reload` shows a stop, an
    expiry, a changed cohort or an unreadable file.
    """
    window = window_seconds(control, seconds, now)
    receiver = receiver_type(ingestion, activation(env, control), bindings(control))
    stop = asyncio.Event()
    watcher = asyncio.create_task(_watch(control, reload, clock, stop, poll)) if reload else None
    beat = asyncio.create_task(_heartbeat(receiver, time.monotonic(), progress))
    try:
        try:
            receipts = await receiver.run(
                max_seconds=window, max_events=events, stop=stop, bounded_window=True
            )
        except StreamError:
            for field in ("callback_error_type", "receive_error_type"):
                error_type = getattr(receiver, field, None)
                if error_type:
                    print(f"{field}={error_type}", file=sys.stderr, flush=True)
            raise
        retries = getattr(receiver, "sql_retries", 0)
        if retries:
            print(f"sql_retries={retries}", file=sys.stderr, flush=True)
        rejected = getattr(receiver, "rejected", None)
        if rejected:
            summary = ",".join(f"{code}={n}" for code, n in sorted(rejected.items()))
            print(
                f"rejected={sum(rejected.values())} reasons={summary}", file=sys.stderr, flush=True
            )
    finally:
        beat.cancel()
        if watcher is not None:
            watcher.cancel()
        await asyncio.gather(
            beat, *([watcher] if watcher is not None else []), return_exceptions=True
        )
    return len(receipts)


def main(argv: Sequence[str], env: Mapping[str, str] | None = None) -> int:
    env = os.environ if env is None else env
    try:
        prepare_private_scratch(env)
        enforce_from_env(env)
    except ContainerHardeningError as error:
        print(f"Refusing to start: {error}", file=sys.stderr, flush=True)
        return 2
    install_diagnostic_redaction()
    print(build_info.startup_line(env), file=sys.stderr, flush=True)
    parser = argparse.ArgumentParser(prog="zava_forward.api.live_receiver")
    parser.add_argument("--control-file", default=env.get("ZF_SIM_CONTROL_FILE", ""))
    parser.add_argument("--seconds", type=float, default=240.0)
    parser.add_argument("--events", type=int, default=1000)
    args = parser.parse_args(list(argv))
    watchdog: threading.Timer | None = None
    try:
        if not args.control_file:
            raise StreamError("CONTROL_REQUIRED")
        control = live_control.load(Path(args.control_file))
        now = datetime.now(UTC)
        window_seconds(control, args.seconds, now)
        watchdog = arm_watchdog(args.seconds)
        count = asyncio.run(
            run_window(
                control,
                env,
                SensorIngestion(persistence(env)),
                args.seconds,
                args.events,
                now,
                reload=lambda: live_control.load(Path(args.control_file)),
            )
        )
    except (StreamError, SystemExit) as error:
        print(f"Cannot run: {error}", file=sys.stderr)
        return 2
    except Exception as error:  # noqa: BLE001 - class name and fixed code only, never a message
        print(f"error_type={type(error).__name__}", file=sys.stderr, flush=True)
        print("Cannot run: RECEIVER_FAILED", file=sys.stderr)
        return 4
    finally:
        if watchdog is not None:
            watchdog.cancel()
    print(f"receipts={count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
