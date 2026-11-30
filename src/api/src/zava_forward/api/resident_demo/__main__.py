"""Start the synthetic resident showcase: python -m zava_forward.api.resident_demo.

Configuration comes only from ZF_DEMO_* and ZF_SQL_* settings (see core/resident_showcase.py).
It refuses to start on any missing, expired, mixed (staff, Entra, AI) or unsafe setting, or when
the SQL allowlist view admits no resident. It never reads the password, only its scrypt verifier.
"""

import logging
import os
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

from zava_forward.core import resident_showcase as rs
from zava_forward.core import resident_showcase_sql as rsql
from zava_forward.core import telemetry
from zava_forward.core.container_hardening import (
    ContainerHardeningError,
    enforce_from_env,
    prepare_private_scratch,
)
from zava_forward.core.diagnostic_logging import install_diagnostic_redaction

from .agenda import Agenda
from .aoai import configured_advisor
from .app import ResidentDemo, serve
from .chat_log import ChatLog
from .rep_grants import load_grants
from .sensor_consent import port_from_env


def main() -> int:
    try:
        prepare_private_scratch()
        enforce_from_env()
    except ContainerHardeningError as error:
        print(f"Refusing to start: {error}", file=sys.stderr, flush=True)
        return 2
    logging.basicConfig(level=logging.INFO)
    install_diagnostic_redaction()
    try:
        telemetry.initialize("zava-forward-resident-demo")
        config = rs.config_from_env(os.environ)
        reader = rsql.ShowcaseReader(rsql.connector(config.sql))
        advisor = configured_advisor(os.environ, rsql.connector(config.sql))
        identity = rs.build_identity_map(reader.list_rows(), datetime.now(UTC))
        if not identity.cases:
            raise rs.ShowcaseConfigError("The allowlist view admits no showcase resident.")
        agenda_path = os.environ.get("ZF_DEMO_AGENDA_PATH")
        try:
            agenda = Agenda(Path(agenda_path)) if agenda_path else None
        except (ValueError, sqlite3.Error):
            raise rs.ShowcaseConfigError(
                "The local synthetic callback agenda is invalid."
            ) from None
        rep_grants = load_grants(os.environ.get("ZF_DEMO_REP_GRANTS_PATH"))
        log_path = os.environ.get("ZF_DEMO_CHAT_LOG_PATH")
        try:
            chat_log = ChatLog(Path(log_path)) if log_path else None
        except (ValueError, sqlite3.Error, OSError):
            raise rs.ShowcaseConfigError(
                "The local synthetic chat learning record is invalid."
            ) from None
    except rs.ShowcaseConfigError as error:
        telemetry.shutdown()
        print(f"Refusing to start: {error}", file=sys.stderr)
        return 2
    except Exception as error:
        telemetry.shutdown()
        print(f"Refusing to start: SQL read failed ({type(error).__name__}).", file=sys.stderr)
        return 2
    app = ResidentDemo(
        reader,
        identity,
        config.verifier,
        rs.SessionCodec(config.session_key, config.expires_at),
        rs.LoginLimiter(),
        config.allowed_hosts,
        config.expires_at,
        config.bind,
        config.port,
        client_address=config.client_address,
        assistant_advisor=advisor,
        agenda=agenda,
        chat_log=chat_log,
        sensor_consent=port_from_env(os.environ),
        representative_grants=rep_grants,
    )
    server = serve(app)
    print(
        f"Synthetic resident showcase on {config.bind}:{app.port} until "
        f"{config.expires_at.isoformat()}; {len(identity.cases)} residents admitted "
        f"({sum(identity.excluded.values())} excluded)",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        telemetry.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
