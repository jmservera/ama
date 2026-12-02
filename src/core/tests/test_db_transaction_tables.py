import unittest

from zava_forward.core.assistants import _SQL_TABLE, _TableTrace


class TableTraceTests(unittest.TestCase):
    def test_tables_recorded_from_statements(self):
        seen = []

        class Obs:
            def tables(self, names):
                seen.extend(names)

        class Db:
            def execute(self, sql, *a):
                return "ok"

        t = _TableTrace(Db(), Obs())
        self.assertEqual(
            t.execute("SELECT * FROM assistant_tasks a JOIN [assistant_events] e ON 1=1"), "ok"
        )
        t.execute("UPDATE cases SET x=1")
        t.execute("INSERT INTO law_provisions (a) VALUES (?)", (1,))
        self.assertEqual(seen, ["assistant_tasks", "assistant_events", "cases", "law_provisions"])
        self.assertTrue(_SQL_TABLE.pattern)
