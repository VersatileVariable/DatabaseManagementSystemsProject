from datetime import date
import unittest

import library_app as app


class FakeCursor:
    def __init__(self, rows):
        self.rows = iter(rows)
        self.calls = []
        self.closed = False
        self.lastrowid = 123

    def execute(self, query, params=None):
        if params is not None and not isinstance(params, tuple):
            raise AssertionError("SQL parameters must be passed as a tuple")
        self.calls.append((query, params))

    def fetchone(self):
        return next(self.rows)

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self, rows):
        self.fake_cursor = FakeCursor(rows)
        self.rollback_count = 0

    def cursor(self):
        return self.fake_cursor

    def rollback(self):
        self.rollback_count += 1


class LibraryErrorPathTests(unittest.TestCase):
    def test_checkout_binds_member_id_as_one_item_tuple(self):
        conn = FakeConnection([None])
        with self.assertRaises(app.NotFound):
            app.checkout_tool(conn, 41, 52, 63, date(2026, 12, 3))
        self.assertEqual(conn.fake_cursor.calls[0][1], (41,))
        self.assertEqual(conn.rollback_count, 1)

    def test_return_missing_checkout_rolls_back(self):
        conn = FakeConnection([None])
        with self.assertRaises(app.NotFound):
            app.return_tool(conn, 700, date(2026, 12, 3))
        self.assertGreaterEqual(conn.rollback_count, 1)

    def test_return_already_returned_checkout_rolls_back(self):
        conn = FakeConnection([(700, 41, 52, date(2026, 12, 1), date(2026, 12, 2))])
        with self.assertRaises(app.AlreadyReturned):
            app.return_tool(conn, 700, date(2026, 12, 3))
        self.assertGreaterEqual(conn.rollback_count, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)