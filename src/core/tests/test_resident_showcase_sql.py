"""The showcase SQL boundary against a real SQL Server.

SQL tests are skipped unless ZF_TEST_MSSQL=1 and ZF_SQL_SERVER is loopback (a throwaway container
that may be wiped, never the pilot database). The password comes from ZF_SQL_PASSWORD in the
process environment of the run and is never stored. The renderer tests always run.
"""

import importlib.util
import json
import os
import unittest
import uuid
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import patch

from zava_forward.core import resident_showcase as rs
from zava_forward.core import resident_showcase_sql as rsql
from zava_forward.core.resident_documents import document_answer

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location(
    "resident_showcase_sql_script", ROOT / "infra" / "scripts" / "resident_showcase_sql.py"
)
script = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
spec.loader.exec_module(script)  # type: ignore[union-attr]

ON = os.environ.get("ZF_TEST_MSSQL") == "1" and os.environ.get("ZF_SQL_SERVER") in (
    "127.0.0.1",
    "localhost",
)
USER = "zf_showcase_user"


def _view_batch() -> str:
    [batch] = [
        batch
        for batch in script.render(USER)
        if "CREATE OR ALTER VIEW resident_showcase.v_resident_case" in batch
    ]
    return str(batch)


if ON:
    import mssql_python


class FakeCursor:
    def __init__(
        self,
        principal: tuple[Any, ...] | None = None,
        owned: int = 0,
        members: int = 0,
        permissions: tuple[tuple[Any, ...], ...] = (),
        public: int = 0,
    ) -> None:
        self.public, self.owned = public, owned
        self.principal, self.members, self.permissions = principal, members, permissions
        self.rows: list[Any] = []
        self.sql: list[str] = []

    def execute(self, sql: str) -> None:
        self.sql.append(sql)
        if "AS owned" in sql:
            self.rows = [(self.owned,)]
        elif "sys.database_principals" in sql:
            self.rows = [self.principal] if self.principal else []
        elif "grantee_principal_id = 0" in sql:
            self.rows = [(self.public,)]
        elif "database_role_members" in sql:
            self.rows = [(self.members,)]
        else:
            self.rows = list(self.permissions)

    def fetchall(self) -> list[Any]:
        return self.rows


CLIENT = "11111111-2222-3333-4444-555555555555"
GOOD_USER = ("E", "EXTERNAL", uuid.UUID(CLIENT).bytes_le)
OK_PERMS = (
    ("G", "CONNECT", 0, None),
    ("G", "SELECT", 1, "resident_showcase.v_resident_case"),
    ("D", "SELECT", 1, "dbo.cases"),
)


class PrincipalVerificationTests(unittest.TestCase):
    def verify(self, **kw: Any) -> None:
        script.verify_principal(FakeCursor(**kw), "id-resident", CLIENT)

    def test_exact_identity_and_view_only_rights_pass(self) -> None:
        self.verify(principal=GOOD_USER, permissions=OK_PERMS)

    def test_only_exact_accounting_procedure_grants_are_allowed(self) -> None:
        self.verify(
            principal=GOOD_USER,
            permissions=OK_PERMS
            + (
                ("G", "EXECUTE", 1, "resident_ai.reserve"),
                ("G", "EXECUTE", 1, "resident_ai.complete"),
            ),
        )
        for grant in (
            ("G", "EXECUTE", 1, "resident_ai.other"),
            ("W", "EXECUTE", 1, "resident_ai.reserve"),
            ("G", "EXECUTE", 3, "resident_ai"),
            ("G", "SELECT", 1, "resident_ai.attempt"),
        ):
            with self.assertRaises(script.PrincipalError):
                self.verify(principal=GOOD_USER, permissions=OK_PERMS + (grant,))

    def test_name_only_reuse_is_refused(self) -> None:
        bad = (
            dict(principal=None),
            dict(principal=("E", "EXTERNAL", uuid.uuid4().bytes_le)),
            dict(principal=("S", "NONE", uuid.UUID(CLIENT).bytes_le)),
            dict(principal=("E", "EXTERNAL", None)),
            dict(principal=GOOD_USER, members=1),
            dict(principal=GOOD_USER, owned=1, permissions=OK_PERMS),
            dict(principal=GOOD_USER, permissions=OK_PERMS, public=1),
            dict(principal=GOOD_USER, permissions=(("G", "SELECT", 1, "dbo.chat"),)),
            dict(principal=GOOD_USER, permissions=(("G", "SELECT", 0, None),)),
            dict(
                principal=GOOD_USER,
                permissions=(("W", "SELECT", 1, "resident_showcase.v_resident_case"),),
            ),
            dict(
                principal=GOOD_USER,
                permissions=(("G", "INSERT", 1, "resident_showcase.v_resident_case"),),
            ),
        )
        for case in bad:
            with self.assertRaises(script.PrincipalError, msg=str(case)):
                self.verify(**case)

    def test_public_database_scope_grants_are_detected_beyond_connect(self) -> None:
        cursor = FakeCursor(principal=GOOD_USER, permissions=OK_PERMS, public=1)
        with self.assertRaises(script.PrincipalError):
            script.verify_principal(cursor, "id-resident", CLIENT)
        text = cursor.sql[-1]
        self.assertIn("NOT ((p.class = 0 AND p.permission_name IN (N'CONNECT'", text)
        self.assertIn("VIEW ANY COLUMN ENCRYPTION KEY DEFINITION", text)
        self.assertIn("p.state IN ('G', 'W')", text)

    def test_apply_without_a_client_id_is_refused_before_connecting(self) -> None:
        self.assertEqual(script.main(["id-resident", "--apply", "srv", "db"]), 2)


class RenderTests(unittest.TestCase):
    def test_view_batch_selection_is_independent_of_batch_order(self) -> None:
        batches = script.render(USER)
        [view] = [
            batch
            for batch in batches
            if "CREATE OR ALTER VIEW resident_showcase.v_resident_case" in batch
        ]
        others = [batch for batch in batches if batch != view]
        for index in range(len(batches)):
            with self.subTest(index=index):
                reordered = others[:index] + [view] + others[index:]
                with patch.object(script, "render", return_value=reordered) as render:
                    self.assertEqual(_view_batch(), view)
                render.assert_called_once_with(USER)

    def test_view_batch_selection_requires_exactly_one_match(self) -> None:
        view = _view_batch()
        for batches in ([], ["SELECT 1"], [view, view]):
            with self.subTest(batches=batches):
                with (
                    patch.object(script, "render", return_value=batches),
                    self.assertRaises(ValueError),
                ):
                    _view_batch()

    def test_principal_substituted_and_validated(self) -> None:
        batches = script.render("id-cutover-test-resident-demo")
        text = "\n".join(batches)
        self.assertIn("[id-cutover-test-resident-demo]", text)
        self.assertNotIn("{{", text)
        for bad in ("", "a", "x]; DROP", "has space", "a" * 61, "semi;colon"):
            with self.assertRaises(ValueError):
                script.render(bad)

    def test_sql_text_has_no_role_membership_or_writes_for_principal(self) -> None:
        text = "\n".join(script.render(USER)).upper()
        for forbidden in (
            "ADD MEMBER",
            "DB_DATAREADER",
            "DB_DATAWRITER",
            "DB_DDLADMIN",
            "GRANT INSERT",
        ):
            self.assertNotIn(forbidden, text)
        self.assertEqual(text.count("GRANT "), 1)
        self.assertIn("GRANT SELECT ON OBJECT::RESIDENT_SHOWCASE.V_RESIDENT_CASE", text)

    def test_authority_comes_from_shared_policy_in_one_atomic_migration_batch(self) -> None:
        batches = script.render(USER)
        text = "\n".join(batches)
        end = rs.AUTHORITY_END.strftime("%Y-%m-%dT%H:%M:%S")
        self.assertEqual(end, "2028-01-01T00:00:00")
        self.assertEqual(text.count(f"valid_to <= '{end}'"), 2)
        self.assertNotIn("{{", text)
        self.assertNotIn("2026-11-01", text)
        [migration] = [batch for batch in batches if "DROP CONSTRAINT" in batch]
        for clause in (
            "SET XACT_ABORT ON",
            "BEGIN TRANSACTION",
            "WITH CHECK",
            "valid_to > valid_from",
            "COMMIT TRANSACTION",
            "ROLLBACK TRANSACTION",
            "THROW;",
        ):
            self.assertIn(clause, migration)

    def test_principal_statement_uses_client_id_sid(self) -> None:
        cid = str(uuid.UUID(int=1))
        statement = script.principal_statement(USER, cid)
        self.assertIn("TYPE = E", statement)
        self.assertIn("0x" + uuid.UUID(cid).bytes_le.hex(), statement)

    def test_reader_selects_only_the_view(self) -> None:
        for sql in (rsql.LIST_SQL, rsql.ONE_SQL):
            self.assertIn("[resident_showcase].[v_resident_case]", sql)
            self.assertNotIn("dbo.", sql)
            self.assertTrue(sql.startswith("SELECT "))

    def test_connection_string_modes(self) -> None:
        msi = rsql.connection_string(
            {"server": "s", "database": "d", "auth": "msi", "client_id": "c"}
        )
        self.assertIn("ActiveDirectoryMSI", msi)
        self.assertIn("UID=c", msi)
        with self.assertRaises(rs.ShowcaseConfigError):
            rsql.connection_string({"server": "s", "database": "d", "auth": "token"})


class _Cursor:
    description = [(name,) for name in rsql.COLUMNS]

    def __init__(self, rows: list[tuple[Any, ...]]) -> None:
        self.rows = rows

    def execute(self, *_: Any) -> None:
        pass

    def fetchmany(self, _: int) -> list[tuple[Any, ...]]:
        return self.rows


class _Conn:
    def __init__(self, rows: list[tuple[Any, ...]]) -> None:
        self.rows = rows

    def cursor(self) -> _Cursor:
        return _Cursor(self.rows)

    def close(self) -> None:
        pass


class MalformedRowTests(unittest.TestCase):
    def _row(self, case_id: str, documents: str) -> tuple[Any, ...]:
        stamp = datetime(2026, 1, 1, tzinfo=UTC)
        return (
            case_id, f"{case_id.lower()}@example.com", 1, "demo", stamp, stamp, 0, "1 High St",
            "Leeds", "LS1 1AA", "Survey", 0, "[]", None, None, "[]", documents,
        )  # fmt: skip

    def test_one_malformed_row_is_skipped_for_the_list_but_still_denied_for_one_case(self) -> None:
        good = json.dumps({"requests": None, "documents": None})
        rows = [self._row("C-1", "not json"), self._row("C-2", good)]
        reader = rsql.ShowcaseReader(lambda: _Conn(rows))
        with self.assertLogs("zava_forward.core.resident_showcase_sql", "WARNING") as logs:
            self.assertEqual([r.case_id for r in reader.list_rows()], ["C-2"])
        self.assertIn("case=C-1 code=document_json", logs.output[0])
        with self.assertRaises(rs.ShowcaseDenied):
            rsql.ShowcaseReader(lambda: _Conn(rows[:1])).fetch_case("C-1")


def _body(email: str, **extra: Any) -> str:
    body = {
        "resident": {"email": email},
        "home": {"address": "1 Test Road", "town": "Testville", "postcode": "TE1 1ST"},
        "measures": ["Loft insulation", "Cavity wall"],
    }
    body.update(extra)
    return json.dumps(body)


@unittest.skipUnless(ON, "opt-in loopback SQL Server")
class SqlBoundaryTests(unittest.TestCase):
    db: str
    base: dict[str, str]
    connect: Callable[[], Any]

    @classmethod
    def setUpClass(cls) -> None:
        cls.db = "show462_" + uuid.uuid4().hex[:8]
        base = {
            "server": os.environ["ZF_SQL_SERVER"],
            "port": os.environ.get("ZF_SQL_PORT", "1433"),
            "auth": "password",
            "user": os.environ.get("ZF_SQL_USER", "sa"),
            "password": os.environ["ZF_SQL_PASSWORD"],
            "trust_cert": "1",
        }
        cls.base = {**base, "database": cls.db}
        admin = rsql.connector({**base, "database": "master"})()
        admin.cursor().execute(f"CREATE DATABASE [{cls.db}] COLLATE Latin1_General_100_BIN2")
        admin.close()
        cls.connect = staticmethod(rsql.connector(cls.base))
        from zava_forward.core.mssqlstore import TABLES

        try:
            cls.q(TABLES["cases"])
            cls.q(f"CREATE USER [{USER}] WITHOUT LOGIN")
            for batch in script.render(USER):
                cls.q(batch)
        except BaseException:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls) -> None:
        conn = rsql.connector({**cls.base, "database": "master"})()
        cur = conn.cursor()
        cur.execute(f"ALTER DATABASE [{cls.db}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE")
        cur.execute(f"DROP DATABASE [{cls.db}]")
        conn.close()

    @classmethod
    def q(cls, sql: str, *params: Any) -> list[Any]:
        conn = cls.connect()
        try:
            cur = conn.cursor()
            cur.execute(sql, params) if params else cur.execute(sql)
            return cur.fetchall() if cur.description else []
        finally:
            conn.close()

    def setUp(self) -> None:
        self.q("DELETE FROM resident_showcase.allowed_case")
        self.q("DELETE FROM cases")
        self.reader = rsql.ShowcaseReader(self.connect)

    def add_case(self, case_id: str, body: str, allow: bool = True, **kw: Any) -> None:
        self.q(
            "INSERT INTO cases (id, seq, stage, area, wave, owner_code, closed, hazard, postcode,"
            " address, body) VALUES (?, 1, ?, 'A', 'W', 'O', ?, 0, 'P', 'A', ?)",
            case_id,
            kw.get("stage", "Survey"),
            kw.get("closed", 0),
            body,
        )
        if allow:
            self.allow(case_id)

    def allow(
        self,
        case_id: str,
        provenance: str = "owner-approved local fixture",
        revoked: int = 0,
        start: str = "2026-10-01T00:00:00",
        end: str = rs.AUTHORITY_END.strftime("%Y-%m-%dT%H:%M:%S"),
    ) -> None:
        self.q(
            "INSERT INTO resident_showcase.allowed_case (case_id, provenance, valid_from, valid_to,"
            " revoked) VALUES (?, ?, ?, ?, ?)",
            case_id,
            provenance,
            start,
            end,
            revoked,
        )

    def as_user(self, sql: str) -> list[Any]:
        conn = self.connect()
        try:
            cur = conn.cursor()
            cur.execute(f"EXECUTE AS USER = '{USER}'")
            cur.execute(sql)
            return cur.fetchall() if cur.description else []
        finally:
            conn.close()

    def test_empty_allowlist_shows_nothing(self) -> None:
        self.add_case("C-1", _body("a@example.com"), allow=False)
        self.assertEqual(self.reader.list_rows(), [])
        self.assertIsNone(self.reader.fetch_case("C-1"))

    def test_allowlisted_clean_row_is_shaped(self) -> None:
        self.add_case("C-1", _body("a@example.com"))
        [row] = self.reader.list_rows()
        self.assertEqual((row.case_id, row.email, row.email_count), ("C-1", "a@example.com", 1))
        self.assertEqual(row.measures, ("Loft insulation", "Cavity wall"))
        self.assertEqual(row.town, "Testville")
        self.assertIsNotNone(row.valid_to.tzinfo)
        self.assertIsNone(rs.exclusion(row, datetime(2026, 10, 25, tzinfo=UTC)))
        self.assertEqual(self.reader.fetch_case("C-1"), row)

    def test_missing_document_projection_requires_view_update_before_image(self) -> None:
        self.add_case("C-1", _body("a@example.com"))
        try:
            self.q(
                "EXEC sys.sp_rename N'resident_showcase.v_resident_case.documents_json', "
                "N'documents_before_525', N'COLUMN'"
            )
            for read in (self.reader.list_rows, lambda: self.reader.fetch_case("C-1")):
                with self.assertRaisesRegex(mssql_python.ProgrammingError, "documents_json"):
                    read()
        finally:
            for batch in script.render(USER):
                self.q(batch)
        [row] = self.reader.list_rows()
        self.assertEqual((row.case_id, row.email), ("C-1", "a@example.com"))
        self.assertEqual(self.reader.fetch_case("C-1"), row)
        self.assertEqual(
            self.as_user(rsql.LIST_SQL), self.as_user(rsql.ONE_SQL.replace("?", "'C-1'"))
        )

    def test_empty_sensor_tables_preserve_valid_empty_history(self) -> None:
        from zava_forward.core.synthetic.sensor_backfill import STOCK_SQL_DDL

        body = json.loads(_body("a@example.com"))
        body["home"]["stock_id"] = "HOME-A"
        self.add_case("C-1", json.dumps(body))
        try:
            for ddl in STOCK_SQL_DDL.split(";"):
                if ddl.strip():
                    self.q(ddl)
            self.q(_view_batch())
            self.assertEqual(
                [
                    tuple(value)
                    for value in self.as_user(
                        "SELECT sensor_home_id, sensors_json FROM resident_showcase.v_resident_case"
                    )
                ],
                [("HOME-A", "[]")],
            )
            [row] = self.reader.list_rows()
            self.assertEqual(row.sensors, ())
            self.assertEqual(self.reader.fetch_case("C-1"), row)
        finally:
            self.q("DROP TABLE IF EXISTS sensor_reading")
            self.q("DROP TABLE IF EXISTS sensor_register")
            self.q(_view_batch())

    def test_string_measures_and_text_columns_are_bounded(self) -> None:
        body = json.loads(_body("a@example.com"))
        body["measures"] = "Loft insulation; Cavity wall"
        self.add_case("C-1", json.dumps(body))
        self.assertEqual(self.reader.list_rows()[0].measures, ("Loft insulation", "Cavity wall"))

    def test_document_projection_is_own_case_named_fields_and_untruncated(self) -> None:
        requests = [dict(id="R1", kind="Survey", how_to_provide="I" * 500)]
        documents = [
            dict(
                id="D1",
                kind="EPC",
                generated=False,
                scan=dict(status="pending", detail="PRIVATE"),
                resident_issues=[dict(severity="error", message="M" * 500)],
                name="PRIVATE-FILENAME",
                summary="PRIVATE-STAFF-NOTE",
                by="PRIVATE-STAFF",
            ),
        ]
        self.add_case(
            "C-1", _body("a@example.com", resident_document_requests=requests, documents=documents)
        )
        self.add_case(
            "C-2",
            _body(
                "b@example.com",
                resident_document_requests=[
                    dict(id="OTHER", kind="Other", how_to_provide="OTHER-RESIDENT")
                ],
            ),
        )
        row = self.reader.fetch_case("C-1")
        assert row is not None
        answer, sources = document_answer(row.documents)
        self.assertIn("I" * 500, answer)
        self.assertIn("M" * 500, answer)
        self.assertIn("Survey: Missing", answer)
        self.assertIn("document D1", sources[-1])
        selected = self.as_user(rsql.ONE_SQL.replace("?", "'C-1'"))
        raw = json.dumps(selected, default=str)
        for absent in ("PRIVATE", "OTHER-RESIDENT"):
            self.assertNotIn(absent, raw)

    def test_document_source_containers_scalars_and_limits_fail_explicitly(self) -> None:
        request = dict(id="R", kind="EPC", how_to_provide="Ask staff")
        document = dict(
            id="D", kind="EPC", generated=False, scan=dict(status="pending"), resident_issues=[]
        )
        mutations: list[dict[str, Any]] = [
            dict(resident_document_requests={}),
            dict(resident_document_requests=7),
            dict(resident_document_requests="bad"),
            dict(documents={}),
            dict(documents=7),
            dict(documents="bad"),
            dict(documents=[7]),
            dict(documents=["bad"]),
            dict(resident_document_requests=[dict(request, id=7)]),
            dict(resident_document_requests=[dict(request, how_to_provide="x" * 501)]),
            dict(resident_document_requests=[dict(request, id=str(n)) for n in range(21)]),
            dict(documents=[dict(document, kind=7)]),
            dict(documents=[dict(document, id="x" * 65)]),
            dict(documents=[dict(document, kind="x" * 4001)]),
            dict(documents=[dict(document, generated="false")]),
            dict(documents=[dict(document, scan={"status": 7})]),
            dict(documents=[dict(document, scan=7)]),
            dict(documents=[dict(document, scan=[])]),
            dict(documents=[dict(document, resident_issues={})]),
            dict(documents=[dict(document, resident_issues=7)]),
            dict(
                documents=[
                    dict(document, resident_issues=[dict(severity="warning", message="x" * 501)])
                ]
            ),
            dict(documents=[dict(document, resident_issues=[dict(severity="error", message=7)])]),
            dict(
                documents=[
                    dict(
                        document,
                        resident_issues=[dict(severity="warning", message="x") for _ in range(11)],
                    )
                ]
            ),
            dict(documents=[dict(document, id=str(n)) for n in range(41)]),
        ]
        self.add_case("C-1", _body("a@example.com"))
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                self.q(
                    "UPDATE cases SET body = ? WHERE id = 'C-1'", _body("a@example.com", **mutation)
                )
                with self.assertRaises(rs.ShowcaseDenied):
                    self.reader.fetch_case("C-1")

    def test_nested_request_and_issue_private_fields_never_leave_the_sql_view(self) -> None:
        self.add_case(
            "C-1",
            _body(
                "a@example.com",
                resident_document_requests=[
                    dict(
                        id="R1",
                        kind="EPC",
                        how_to_provide="Ask staff for a secure link.",
                        staff_note="PRIVATE-REQUEST-NOTE",
                        internal={"data": "PRIVATE-REQUEST-NESTED"},
                    )
                ],
                documents=[
                    dict(
                        id="D1",
                        kind="EPC",
                        generated=False,
                        scan=dict(status="clean"),
                        resident_issues=[
                            dict(
                                severity="warning",
                                message="Page 2 is hard to read.",
                                staff_note="PRIVATE-ISSUE-NOTE",
                                internal={"data": "PRIVATE-ISSUE-NESTED"},
                            )
                        ],
                    )
                ],
            ),
        )
        raw = self.as_user(rsql.ONE_SQL.replace("?", "'C-1'"))
        serialized = json.dumps(raw, default=str)
        self.assertNotIn("PRIVATE-", serialized)
        self.assertNotIn("staff_note", serialized)
        self.assertNotIn("internal", serialized)
        row = self.reader.fetch_case("C-1")
        assert row is not None
        answer, sources = document_answer(row.documents)
        self.assertIn("secure link", answer)
        self.assertIn("Page 2 is hard to read", answer)
        self.assertIn("document D1", sources[-1])

    def test_document_unknown_empty_and_exact_source_limits_survive_view(self) -> None:
        self.add_case("C-1", _body("a@example.com"))
        for fields, empty in (
            ({}, False),
            (dict(resident_document_requests=None, documents=None), False),
            (dict(resident_document_requests=[], documents=[]), True),
        ):
            self.q("UPDATE cases SET body = ? WHERE id = 'C-1'", _body("a@example.com", **fields))
            row = self.reader.fetch_case("C-1")
            assert row is not None
            self.assertEqual(row.documents.requests, () if empty else None)
            self.assertEqual(row.documents.documents, () if empty else None)
        self.q(
            "UPDATE cases SET body = ? WHERE id = 'C-1'",
            _body(
                "a@example.com",
                resident_document_requests=[
                    dict(id=str(n).zfill(64), kind="K" * 80, how_to_provide="I" * 500)
                    for n in range(20)
                ],
                documents=[
                    dict(
                        id=str(n).zfill(64),
                        kind="K" * 80,
                        generated=False,
                        scan=dict(status="X" * 80),
                        resident_issues=[
                            dict(severity="warning", message="M" * 500) for _ in range(10)
                        ],
                    )
                    for n in range(40)
                ],
            ),
        )
        row = self.reader.fetch_case("C-1")
        assert row is not None
        answer, sources = document_answer(row.documents)
        self.assertEqual(len(sources), 60)
        self.assertEqual(answer.count("M" * 500), 400)

    def test_duplicate_counts_include_non_allowlisted_cases_and_variants(self) -> None:
        self.add_case("C-1", _body("a@example.com"))
        self.add_case("C-2", _body(" A@EXAMPLE.COM "), allow=False)
        [row] = self.reader.list_rows()
        self.assertEqual(row.email_count, 2)
        self.assertEqual(rs.exclusion(row, datetime(2026, 10, 25, tzinfo=UTC)), "email_duplicate")

    def test_unicode_lookalike_does_not_collide_and_is_excluded(self) -> None:
        self.add_case("C-1", _body("a@example.com"))
        self.add_case("C-2", _body("ａ@example.com"))
        rows = {r.case_id: r for r in self.reader.list_rows()}
        self.assertEqual(rows["C-1"].email_count, 1)
        self.assertEqual(
            rs.exclusion(rows["C-2"], datetime(2026, 10, 25, tzinfo=UTC)), "email_form"
        )

    def test_malformed_missing_and_non_string_email_rows_are_not_shown(self) -> None:
        self.add_case("C-1", "not json at all")
        self.add_case("C-2", json.dumps({"resident": {}}))
        self.add_case("C-3", json.dumps({"resident": {"email": ["a@example.com"]}}))
        self.add_case("C-4", json.dumps({"resident": {"email": {"x": 1}}}))
        self.add_case("C-5", _body("ok@example.com"))
        self.assertEqual([r.case_id for r in self.reader.list_rows()], ["C-5"])

    def test_other_domain_row_is_shown_to_app_which_excludes_it(self) -> None:
        self.add_case("C-1", _body("a@example.org"))
        [row] = self.reader.list_rows()
        self.assertEqual(rs.exclusion(row, datetime(2026, 10, 25, tzinfo=UTC)), "email_form")

    def test_revoked_and_expired_rows_are_excluded_by_domain(self) -> None:
        self.add_case("C-1", _body("a@example.com"), allow=False)
        self.add_case("C-2", _body("b@example.com"), allow=False)
        self.allow("C-1", revoked=1)
        self.allow("C-2", end="2026-10-25T00:00:01")
        now = datetime(2026, 10, 25, 12, tzinfo=UTC)
        reasons = {r.case_id: rs.exclusion(r, now) for r in self.reader.list_rows()}
        self.assertEqual(reasons, {"C-1": "revoked", "C-2": "window"})

    def test_more_than_cap_fails_closed(self) -> None:
        for i in range(rs.MAX_MAPPINGS + 1):
            self.add_case(f"C-{i:04d}", _body(f"u{i}@example.com"))
        with self.assertRaises(rs.ShowcaseConfigError):
            self.reader.list_rows()

    def test_table_checks_reject_blank_provenance_and_late_window(self) -> None:
        self.add_case("C-1", _body("a@example.com"), allow=False)
        with self.assertRaises(mssql_python.Error):
            self.allow("C-1", provenance="   ")
        with self.assertRaises(mssql_python.Error):
            self.allow("C-1", end="2028-01-01T00:00:01")
        with self.assertRaises(mssql_python.Error):
            self.allow("C-1", end="2026-10-01T00:00:00")
        self.allow("C-1", end="2027-02-01T00:00:00")
        self.allow("C-2", end="2028-01-01T00:00:00")

    def test_existing_november_constraint_migrates_and_reapply_preserves_rows_and_rights(
        self,
    ) -> None:
        self.add_case("C-1", _body("a@example.com"), allow=False)
        self.allow("C-1", revoked=1, end="2026-11-01T00:00:00")
        original = self.q("SELECT * FROM resident_showcase.allowed_case")
        self.q("ALTER TABLE resident_showcase.allowed_case DROP CONSTRAINT ck_allowed_case_window")
        self.q(
            "ALTER TABLE resident_showcase.allowed_case WITH CHECK ADD CONSTRAINT "
            "ck_allowed_case_window CHECK "
            "(valid_to > valid_from AND valid_to <= '2026-11-01T00:00:00')"
        )
        for _ in range(2):
            for batch in script.render(USER):
                self.q(batch)
            self.assertEqual(self.q("SELECT * FROM resident_showcase.allowed_case"), original)
            [definition, disabled, untrusted] = self.q(
                "SELECT definition, is_disabled, is_not_trusted FROM sys.check_constraints "
                "WHERE parent_object_id = OBJECT_ID(N'resident_showcase.allowed_case') "
                "AND name = N'ck_allowed_case_window'"
            )[0]
            self.assertIn("2028-01-01T00:00:00", definition)
            self.assertEqual((disabled, untrusted), (False, False))
            self.assertEqual(len(self.as_user(rsql.LIST_SQL)), 1)
            with self.assertRaises(mssql_python.Error):
                self.as_user("SELECT * FROM dbo.cases")
            conn = self.connect()
            try:
                script.verify_rights(conn.cursor(), USER)
            finally:
                conn.close()
        self.add_case("C-2", _body("b@example.com"))
        [admitted] = [r for r in self.reader.list_rows() if r.case_id == "C-2"]
        self.assertIsNone(rs.exclusion(admitted, datetime(2026, 11, 1, tzinfo=UTC)))
        self.assertIsNone(rs.exclusion(admitted, datetime(2027, 1, 31, 23, 59, 59, tzinfo=UTC)))
        self.assertEqual(rs.exclusion(admitted, rs.AUTHORITY_END), "window")

    def test_failed_migration_rolls_back_original_check_and_leaves_no_transaction(self) -> None:
        self.q(
            "ALTER TABLE resident_showcase.allowed_case NOCHECK CONSTRAINT ck_allowed_case_window"
        )
        beyond_cap = rs.AUTHORITY_END + timedelta(seconds=1)
        self.allow("C-1", end=beyond_cap.strftime("%Y-%m-%dT%H:%M:%S"))
        query = (
            "SELECT definition, is_disabled, is_not_trusted FROM sys.check_constraints "
            "WHERE parent_object_id = OBJECT_ID(N'resident_showcase.allowed_case') "
            "AND name = N'ck_allowed_case_window'"
        )
        original_check = self.q(query)
        original_rows = self.q("SELECT * FROM resident_showcase.allowed_case")
        [migration] = [batch for batch in script.render(USER) if "DROP CONSTRAINT" in batch]
        conn = self.connect()
        try:
            cur = conn.cursor()
            with self.assertRaises(mssql_python.Error):
                cur.execute(migration)
            cur.execute("SELECT @@TRANCOUNT")
            self.assertEqual(cur.fetchall()[0][0], 0)
            self.assertEqual(self.q(query), original_check)
            self.assertEqual(self.q("SELECT * FROM resident_showcase.allowed_case"), original_rows)
        finally:
            conn.close()
            self.q("DELETE FROM resident_showcase.allowed_case")
            self.q(migration)

    def test_principal_reads_only_the_view(self) -> None:
        self.add_case("C-1", _body("a@example.com"))
        self.assertEqual(len(self.as_user(rsql.LIST_SQL)), 1)
        denied = (
            "SELECT TOP 1 id FROM dbo.cases",
            "SELECT TOP 1 case_id FROM resident_showcase.allowed_case",
            "INSERT INTO dbo.cases (id, seq, stage, area, wave, owner_code, closed, hazard,"
            " postcode, address, body) VALUES ('X', 1, 's', 'a', 'w', 'o', 0, 0, 'p', 'a', '{}')",
            "UPDATE dbo.cases SET stage = 'x'",
            "DELETE FROM dbo.cases",
            "INSERT INTO resident_showcase.allowed_case VALUES"
            " ('C-9', 'p', '2026-10-01', '2026-10-02', 0)",
            "UPDATE resident_showcase.allowed_case SET revoked = 0",
            "CREATE TABLE dbo.zf_should_fail (x INT)",
            "CREATE VIEW dbo.zf_should_fail AS SELECT 1 AS x",
            "ALTER TABLE dbo.cases ADD zf_x INT",
            "DROP VIEW resident_showcase.v_resident_case",
        )
        for sql in denied:
            with self.assertRaises(mssql_python.Error, msg=sql):
                self.as_user(sql)

    def test_principal_has_no_roles_and_single_effective_permission(self) -> None:
        roles = self.q(
            "SELECT COUNT(*) FROM sys.database_role_members m JOIN sys.database_principals u"
            " ON u.principal_id = m.member_principal_id WHERE u.name = ?",
            USER,
        )
        self.assertEqual(roles[0][0], 0)
        view = self.as_user(
            "SELECT permission_name FROM sys.fn_my_permissions("
            "'resident_showcase.v_resident_case', 'OBJECT')"
        )
        self.assertEqual({r[0] for r in view}, {"SELECT"})
        for target in ("dbo.cases", "resident_showcase.allowed_case"):
            perms = self.as_user(
                f"SELECT permission_name FROM sys.fn_my_permissions('{target}', 'OBJECT')"
            )
            self.assertEqual(perms, [], target)
        database = {
            r[0]
            for r in self.as_user(
                "SELECT permission_name FROM sys.fn_my_permissions(NULL, 'DATABASE')"
            )
        }
        public_defaults = {
            "CONNECT",
            "VIEW ANY COLUMN ENCRYPTION KEY DEFINITION",
            "VIEW ANY COLUMN MASTER KEY DEFINITION",
        }
        self.assertLessEqual(database, public_defaults)

    def rights(self, name: str) -> None:
        conn = self.connect()
        try:
            script.verify_rights(conn.cursor(), name)
        finally:
            conn.close()

    def scratch_user(self, name: str, *statements: str) -> None:
        self.addCleanup(self.cleanup_user, name)
        self.q(f"CREATE USER [{name}] WITHOUT LOGIN")
        for statement in statements:
            self.q(statement)

    @classmethod
    def cleanup_user(cls, name: str) -> None:
        for sql in (
            "DROP SCHEMA IF EXISTS [zf_owned]",
            "DROP TABLE IF EXISTS dbo.zf_public_probe",
            f"ALTER ROLE db_datareader DROP MEMBER [{name}]",
            f"DROP USER IF EXISTS [{name}]",
        ):
            try:
                cls.q(sql)
            except Exception:  # noqa: BLE001 - best-effort scratch cleanup of absent objects
                continue

    def test_real_sql_clean_principal_passes_and_defaults_are_allowed(self) -> None:
        self.rights(USER)
        # the default public database-scope grants are present and must not be refused
        defaults = {
            r[0]
            for r in self.q(
                "SELECT permission_name FROM sys.database_permissions "
                "WHERE grantee_principal_id = 0 AND class = 0"
            )
        }
        self.assertEqual(
            defaults,
            {
                "VIEW ANY COLUMN ENCRYPTION KEY DEFINITION",
                "VIEW ANY COLUMN MASTER KEY DEFINITION",
            },
        )

    def test_real_sql_public_grant_on_user_table_is_refused(self) -> None:
        self.q("CREATE TABLE dbo.zf_public_probe (a int)")
        self.addCleanup(self.q, "DROP TABLE IF EXISTS dbo.zf_public_probe")
        self.q("GRANT SELECT ON OBJECT::dbo.zf_public_probe TO public")
        with self.assertRaises(script.PrincipalError):
            self.rights(USER)

    def test_real_sql_public_database_scope_grant_is_refused(self) -> None:
        self.q("GRANT VIEW DEFINITION TO public")
        self.addCleanup(self.q, "REVOKE VIEW DEFINITION FROM public")
        with self.assertRaises(script.PrincipalError):
            self.rights(USER)

    def test_real_sql_public_privileged_and_principal_grants_are_refused(self) -> None:
        name = "zf_target_probe"
        self.scratch_user(name)
        for grant in (
            f"GRANT IMPERSONATE ON USER::[{name}] TO public",
            "GRANT ALTER ANY USER TO public",
            "GRANT CONTROL ON SCHEMA::dbo TO public",
            f"GRANT VIEW DEFINITION ON USER::[{name}] TO public",
            "GRANT EXECUTE TO public",
        ):
            with self.subTest(grant=grant):
                self.q(grant)
                try:
                    with self.assertRaises(script.PrincipalError):
                        self.rights(USER)
                finally:
                    self.q(
                        grant.replace("GRANT", "REVOKE", 1).replace(" TO public", " FROM public")
                    )
        self.rights(USER)

    def test_real_sql_schema_owner_is_refused(self) -> None:
        name = "zf_owner_probe"
        self.scratch_user(name)
        self.q(f"CREATE SCHEMA [zf_owned] AUTHORIZATION [{name}]")
        with self.assertRaises(script.PrincipalError):
            self.rights(name)

    def test_real_sql_role_member_is_refused(self) -> None:
        name = "zf_role_probe"
        self.scratch_user(name, f"ALTER ROLE db_datareader ADD MEMBER [{name}]")
        with self.assertRaises(script.PrincipalError):
            self.rights(name)

    def test_apply_is_idempotent_and_keeps_data(self) -> None:
        self.add_case("C-1", _body("a@example.com"))
        for batch in script.render(USER):
            self.q(batch)
        self.assertEqual(len(self.reader.list_rows()), 1)


if __name__ == "__main__":
    unittest.main()
