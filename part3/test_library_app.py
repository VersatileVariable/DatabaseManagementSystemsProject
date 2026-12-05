"""
Extra local tests for library_app.py (Part 3).

These go beyond test_public.py and mirror the rubric items. They are for
your own checking only -- do NOT put this file in your submission zip.

How to run (from the folder that contains library_app.py):
    python test_library_app.py            # or: python -m unittest -v test_library_app

Before running:
  1. Fill in the CONFIG section below (DB login, table/column names, and
     fixture IDs you look up in your own data).
  2. Make sure the `mysql` command-line client is on your PATH, because the
     tests reload library_setup.sql before every test so each one starts from
     clean data. (Set RESET_BEFORE_EACH_TEST = False to turn this off.)

Any test whose config values are still None is SKIPPED (not failed), so you
can fill things in gradually.
"""

import os
import subprocess
import unittest
from datetime import date, timedelta
from decimal import Decimal

import mysql.connector

import library_app as app

# =============================== CONFIG ==================================
DB_CONFIG = dict(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "library_part3"),
)

SETUP_SQL = os.getenv("SETUP_SQL", "library_setup.sql")
MYSQL_CLI = os.getenv("MYSQL_CLI", "mysql")
RESET_BEFORE_EACH_TEST = True

# --- Table / column names: copy these from library_setup.sql -------------
MEMBER_TABLE = "member"
MEMBER_COLS = dict(id="member_id", first="first_name", last="last_name", email="email")

TOOL_TABLE = "tool"
TOOL_COLS = dict(id="tool_id", name="tool_name")

CHECKOUT_TABLE = "checkout"
CHECKOUT_COLS = dict(
    id="checkout_id", member="member_id", tool="tool_id", staff="staff_id",
    checkout_date="checkout_date", due_date="due_date",
    return_date="return_date", late_fee="late_fee",
)

# --- Fixture IDs: look these up in YOUR data ------------------------------
STAFF_ID = 1                     # any existing staff member
ACTIVE_MEMBER_ID = 2182          # active (not suspended); ideally has past checkouts
AVAILABLE_TOOL_IDS = [210, 216, 221, 223, 231, 233, 244, 245]
                                 # good-condition, not checked out, NO certification
                                 # needed. Need BORROWING_LIMIT + 1 of them.
LOAN_DAYS_FOR_FIRST_TOOL = 7     # max loan length (days) of AVAILABLE_TOOL_IDS[0]'s category

SUSPENDED_MEMBER_ID = 1856
CHECKED_OUT_TOOL_ID = 603        # tool that currently has an open checkout
NEEDS_REPAIR_TOOL_ID = 214
RETIRED_TOOL_ID = 224

CERT_TOOL_ID = 209               # available tool whose category requires certification
UNCERTIFIED_MEMBER_ID = 1846     # active, under the limit, NOT certified for that category
CERTIFIED_MEMBER_ID = 1853       # active, under limit, IS certified for it

NAME_FRAGMENT = "an"             # something that matches a few members
QUOTE_FRAGMENT = "O'"            # input with a quote; must not crash
MISSING_ID = 999999              # an ID that exists in no table

CHECKOUT_DATE = date(2026, 12, 1)


def expected_late_fee(days_late, tool_id):
    """EDIT ME: return the Part 2 late fee (as a Decimal) for a return that
    is `days_late` days past the due date. Example of a flat daily rate:
        return Decimal("0.50") * days_late
    Leave the raise in place to skip the late-fee amount check."""
    raise NotImplementedError
# ============================ END CONFIG =================================


def reset_database():
    """Reload library_setup.sql with the mysql CLI so every test starts clean."""
    env = dict(os.environ, MYSQL_PWD=DB_CONFIG["password"])
    cmd = [MYSQL_CLI, "-h", DB_CONFIG["host"], "-P", str(DB_CONFIG["port"]),
           "-u", DB_CONFIG["user"], DB_CONFIG["database"]]
    with open(SETUP_SQL, "rb") as sql_file:
        result = subprocess.run(cmd, stdin=sql_file, env=env, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError("Reset failed:\n" + result.stderr.decode(errors="replace"))


class LibraryTestCase(unittest.TestCase):
    """Base class: fresh data, one connection for library_app (self.conn) and a
    separate one for checking results (self.check). Because the check connection
    is separate, it only sees data your code actually COMMITTED."""

    def setUp(self):
        if RESET_BEFORE_EACH_TEST:
            reset_database()
        self.conn = mysql.connector.connect(use_pure=True, **DB_CONFIG)
        self.check = mysql.connector.connect(use_pure=True, **DB_CONFIG)

    def tearDown(self):
        for c in (self.conn, self.check):
            try:
                c.close()
            except Exception:
                pass

    # ---- helpers ----------------------------------------------------------
    def need(self, *values):
        if any(v is None for v in values):
            self.skipTest("fill in the CONFIG values for this test")

    def call(self, func, *args):
        """Call a library_app function, then confirm the transaction was closed
        and the connection was left open, whether it returned or raised."""
        try:
            return func(self.conn, *args)
        finally:
            self.assertTrue(self.conn.is_connected(),
                            f"{func.__name__} closed the connection")
            self.assertFalse(self.conn.in_transaction,
                             f"{func.__name__} returned without commit()/rollback()")

    def query(self, sql, params=()):
        cur = self.check.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close()
        self.check.commit()  # end snapshot so the next read sees fresh data
        return rows

    def checkout_row(self, checkout_id):
        c = CHECKOUT_COLS
        rows = self.query(
            f"SELECT {c['member']}, {c['tool']}, {c['staff']}, {c['checkout_date']}, "
            f"{c['due_date']}, {c['return_date']}, {c['late_fee']} "
            f"FROM {CHECKOUT_TABLE} WHERE {c['id']} = %s", (checkout_id,))
        return rows[0] if rows else None

    def checkout_count(self):
        return self.query(f"SELECT COUNT(*) FROM {CHECKOUT_TABLE}")[0][0]

    def open_checkouts(self, member_id):
        c = CHECKOUT_COLS
        return self.query(
            f"SELECT COUNT(*) FROM {CHECKOUT_TABLE} "
            f"WHERE {c['member']} = %s AND {c['return_date']} IS NULL", (member_id,))[0][0]

    def assert_checkout_fails(self, exc, member_id, tool_id, staff_id=None):
        """Checkout must raise `exc` and must not insert a row."""
        before = self.checkout_count()
        with self.assertRaises(exc):
            self.call(app.checkout_tool, member_id, tool_id,
                      STAFF_ID if staff_id is None else staff_id, CHECKOUT_DATE)
        self.assertEqual(self.checkout_count(), before, "a failed checkout left a row behind")


# ============================ find_members ================================
class TestFindMembers(LibraryTestCase):

    def expected_members(self, fragment):
        """Python-side filter of all members (independent of your SQL)."""
        m = MEMBER_COLS
        rows = self.query(f"SELECT {m['id']}, {m['first']}, {m['last']}, {m['email']} "
                          f"FROM {MEMBER_TABLE}")
        frag = fragment.lower()
        hits = [r for r in rows if frag in r[1].lower() or frag in r[2].lower()]
        return sorted(hits, key=lambda r: r[0])

    def test_basic_search(self):
        result = self.call(app.find_members, NAME_FRAGMENT)
        self.assertIsInstance(result, list)
        self.assertGreater(len(result), 0, "pick a NAME_FRAGMENT that matches someone")
        self.assertEqual([tuple(r) for r in result], self.expected_members(NAME_FRAGMENT))

    def test_ignores_case(self):
        lower = self.call(app.find_members, NAME_FRAGMENT.lower())
        upper = self.call(app.find_members, NAME_FRAGMENT.upper())
        self.assertEqual(lower, upper)

    def test_sorted_by_member_id(self):
        ids = [r[0] for r in self.call(app.find_members, NAME_FRAGMENT)]
        self.assertEqual(ids, sorted(ids))

    def test_input_with_quote(self):
        result = self.call(app.find_members, QUOTE_FRAGMENT)
        self.assertEqual([tuple(r) for r in result], self.expected_members(QUOTE_FRAGMENT))

    def test_no_match_returns_empty_list(self):
        self.assertEqual(self.call(app.find_members, "zzqxnomatchzz"), [])


# =========================== member_history ===============================
class TestMemberHistory(LibraryTestCase):

    def test_correct_rows_and_order(self):
        self.need(ACTIVE_MEMBER_ID)
        c, t = CHECKOUT_COLS, TOOL_COLS
        expected = self.query(
            f"SELECT co.{c['id']}, tl.{t['name']}, co.{c['checkout_date']}, co.{c['due_date']}, "
            f"co.{c['return_date']}, co.{c['late_fee']} "
            f"FROM {CHECKOUT_TABLE} co JOIN {TOOL_TABLE} tl ON tl.{t['id']} = co.{c['tool']} "
            f"WHERE co.{c['member']} = %s", (ACTIVE_MEMBER_ID,))
        expected.sort(key=lambda r: (r[2], r[0]))  # checkout_date, then checkout_id

        result = self.call(app.member_history, ACTIVE_MEMBER_ID)
        self.assertIsInstance(result, list)
        for row in result:
            self.assertEqual(len(row), 6, "each row needs 6 columns")
        self.assertEqual([tuple(r) for r in result], expected)

    def test_dates_and_money_types(self):
        self.need(ACTIVE_MEMBER_ID)
        for row in self.call(app.member_history, ACTIVE_MEMBER_ID):
            self.assertIsInstance(row[2], date)
            self.assertIsInstance(row[3], date)
            if row[5] is not None:
                self.assertIsInstance(row[5], Decimal)

    def test_new_checkout_appears(self):
        self.need(ACTIVE_MEMBER_ID, STAFF_ID)
        if not AVAILABLE_TOOL_IDS:
            self.skipTest("fill in AVAILABLE_TOOL_IDS")
        new_id = self.call(app.checkout_tool, ACTIVE_MEMBER_ID, AVAILABLE_TOOL_IDS[0],
                           STAFF_ID, CHECKOUT_DATE)
        ids = [r[0] for r in self.call(app.member_history, ACTIVE_MEMBER_ID)]
        self.assertIn(new_id, ids)

    def test_missing_member(self):
        with self.assertRaises(app.NotFound):
            self.call(app.member_history, MISSING_ID)


# ============================ checkout_tool ===============================
class TestCheckoutTool(LibraryTestCase):

    def test_successful_checkout(self):
        self.need(ACTIVE_MEMBER_ID, STAFF_ID, LOAN_DAYS_FOR_FIRST_TOOL)
        if not AVAILABLE_TOOL_IDS:
            self.skipTest("fill in AVAILABLE_TOOL_IDS")
        tool = AVAILABLE_TOOL_IDS[0]
        new_id = self.call(app.checkout_tool, ACTIVE_MEMBER_ID, tool, STAFF_ID, CHECKOUT_DATE)
        self.assertIsInstance(new_id, int)

        row = self.checkout_row(new_id)
        self.assertIsNotNone(row, "new checkout row not found (was it committed?)")
        member, tool_id, staff, out_date, due, returned, fee = row
        self.assertEqual((member, tool_id, staff), (ACTIVE_MEMBER_ID, tool, STAFF_ID))
        self.assertEqual(out_date, CHECKOUT_DATE)
        self.assertEqual(due, CHECKOUT_DATE + timedelta(days=LOAN_DAYS_FOR_FIRST_TOOL))
        self.assertIsNone(returned)
        self.assertEqual(fee, 0)

    def test_missing_member(self):
        self.need(STAFF_ID)
        if not AVAILABLE_TOOL_IDS:
            self.skipTest("fill in AVAILABLE_TOOL_IDS")
        self.assert_checkout_fails(app.NotFound, MISSING_ID, AVAILABLE_TOOL_IDS[0])

    def test_missing_tool(self):
        self.need(ACTIVE_MEMBER_ID, STAFF_ID)
        self.assert_checkout_fails(app.NotFound, ACTIVE_MEMBER_ID, MISSING_ID)

    def test_missing_staff(self):
        self.need(ACTIVE_MEMBER_ID)
        if not AVAILABLE_TOOL_IDS:
            self.skipTest("fill in AVAILABLE_TOOL_IDS")
        self.assert_checkout_fails(app.NotFound, ACTIVE_MEMBER_ID, AVAILABLE_TOOL_IDS[0],
                                   staff_id=MISSING_ID)

    def test_suspended_member(self):
        self.need(SUSPENDED_MEMBER_ID, STAFF_ID)
        if not AVAILABLE_TOOL_IDS:
            self.skipTest("fill in AVAILABLE_TOOL_IDS")
        self.assert_checkout_fails(app.MemberSuspended, SUSPENDED_MEMBER_ID, AVAILABLE_TOOL_IDS[0])

    def test_tool_already_checked_out(self):
        self.need(ACTIVE_MEMBER_ID, STAFF_ID, CHECKED_OUT_TOOL_ID)
        self.assert_checkout_fails(app.ToolUnavailable, ACTIVE_MEMBER_ID, CHECKED_OUT_TOOL_ID)

    def test_tool_needs_repair(self):
        self.need(ACTIVE_MEMBER_ID, STAFF_ID, NEEDS_REPAIR_TOOL_ID)
        self.assert_checkout_fails(app.ToolUnavailable, ACTIVE_MEMBER_ID, NEEDS_REPAIR_TOOL_ID)

    def test_tool_retired(self):
        self.need(ACTIVE_MEMBER_ID, STAFF_ID, RETIRED_TOOL_ID)
        self.assert_checkout_fails(app.ToolUnavailable, ACTIVE_MEMBER_ID, RETIRED_TOOL_ID)

    def test_certification_required(self):
        self.need(UNCERTIFIED_MEMBER_ID, STAFF_ID, CERT_TOOL_ID)
        self.assert_checkout_fails(app.CertificationRequired, UNCERTIFIED_MEMBER_ID, CERT_TOOL_ID)

    def test_certified_member_can_borrow(self):
        self.need(CERTIFIED_MEMBER_ID, STAFF_ID, CERT_TOOL_ID)
        new_id = self.call(app.checkout_tool, CERTIFIED_MEMBER_ID, CERT_TOOL_ID,
                           STAFF_ID, CHECKOUT_DATE)
        self.assertIsNotNone(self.checkout_row(new_id))

    def test_borrowing_limit(self):
        self.need(ACTIVE_MEMBER_ID, STAFF_ID)
        limit = app.BORROWING_LIMIT
        already_out = self.open_checkouts(ACTIVE_MEMBER_ID)
        room = limit - already_out
        if room > 0 and len(AVAILABLE_TOOL_IDS) < room + 1:
            self.skipTest(f"need at least {room + 1} AVAILABLE_TOOL_IDS")
        # Checkouts up to the limit should succeed...
        for tool in AVAILABLE_TOOL_IDS[:max(room, 0)]:
            self.call(app.checkout_tool, ACTIVE_MEMBER_ID, tool, STAFF_ID, CHECKOUT_DATE)
        self.assertEqual(self.open_checkouts(ACTIVE_MEMBER_ID), max(limit, already_out))
        # ...and one more must fail.
        self.assert_checkout_fails(app.BorrowingLimitReached, ACTIVE_MEMBER_ID,
                                   AVAILABLE_TOOL_IDS[max(room, 0)])

    # ---- order of checks: the first failing rule wins ----------------------
    def test_order_missing_staff_beats_suspended(self):
        self.need(SUSPENDED_MEMBER_ID, CHECKED_OUT_TOOL_ID)
        self.assert_checkout_fails(app.NotFound, SUSPENDED_MEMBER_ID, CHECKED_OUT_TOOL_ID,
                                   staff_id=MISSING_ID)

    def test_order_suspended_beats_unavailable(self):
        self.need(SUSPENDED_MEMBER_ID, STAFF_ID, NEEDS_REPAIR_TOOL_ID)
        self.assert_checkout_fails(app.MemberSuspended, SUSPENDED_MEMBER_ID, NEEDS_REPAIR_TOOL_ID)

    def test_order_unavailable_beats_certification(self):
        # A checked-out tool should report ToolUnavailable even for an uncertified member.
        self.need(UNCERTIFIED_MEMBER_ID, STAFF_ID, CERT_TOOL_ID, CERTIFIED_MEMBER_ID)
        self.call(app.checkout_tool, CERTIFIED_MEMBER_ID, CERT_TOOL_ID, STAFF_ID, CHECKOUT_DATE)
        self.assert_checkout_fails(app.ToolUnavailable, UNCERTIFIED_MEMBER_ID, CERT_TOOL_ID)


# ============================= return_tool ================================
class TestReturnTool(LibraryTestCase):

    def fresh_checkout(self):
        """Check out AVAILABLE_TOOL_IDS[0] and return (checkout_id, due_date)."""
        self.need(ACTIVE_MEMBER_ID, STAFF_ID)
        if not AVAILABLE_TOOL_IDS:
            self.skipTest("fill in AVAILABLE_TOOL_IDS")
        new_id = self.call(app.checkout_tool, ACTIVE_MEMBER_ID, AVAILABLE_TOOL_IDS[0],
                           STAFF_ID, CHECKOUT_DATE)
        return new_id, self.checkout_row(new_id)[4]

    def assert_return_stored(self, checkout_id, return_date, fee):
        row = self.checkout_row(checkout_id)
        self.assertEqual(row[5], return_date, "return_date not stored (was it committed?)")
        self.assertEqual(row[6], fee, "stored late_fee differs from returned fee")

    def test_late_return(self):
        checkout_id, due = self.fresh_checkout()
        days_late = 5
        returned_on = due + timedelta(days=days_late)
        fee = self.call(app.return_tool, checkout_id, returned_on)
        self.assertIsInstance(fee, Decimal)
        self.assertGreater(fee, 0)
        self.assert_return_stored(checkout_id, returned_on, fee)
        try:
            expected = expected_late_fee(days_late, AVAILABLE_TOOL_IDS[0])
        except NotImplementedError:
            self.skipTest("fill in expected_late_fee() to check the amount")
        self.assertEqual(fee, expected)

    def test_on_time_return(self):
        checkout_id, due = self.fresh_checkout()
        fee = self.call(app.return_tool, checkout_id, due)
        self.assertIsInstance(fee, Decimal)
        self.assertEqual(fee, Decimal("0.00"))
        self.assert_return_stored(checkout_id, due, fee)

    def test_early_return(self):
        checkout_id, _ = self.fresh_checkout()
        fee = self.call(app.return_tool, checkout_id, CHECKOUT_DATE)
        self.assertEqual(fee, Decimal("0.00"))

    def test_tool_available_again_after_return(self):
        checkout_id, due = self.fresh_checkout()
        self.call(app.return_tool, checkout_id, due)
        again = self.call(app.checkout_tool, ACTIVE_MEMBER_ID, AVAILABLE_TOOL_IDS[0],
                          STAFF_ID, due)
        self.assertIsNotNone(self.checkout_row(again))

    def test_missing_checkout(self):
        with self.assertRaises(app.NotFound):
            self.call(app.return_tool, MISSING_ID, CHECKOUT_DATE)

    def test_already_returned(self):
        checkout_id, due = self.fresh_checkout()
        self.call(app.return_tool, checkout_id, due)
        with self.assertRaises(app.AlreadyReturned):
            self.call(app.return_tool, checkout_id, due + timedelta(days=1))
        self.assertEqual(self.checkout_row(checkout_id)[5], due,
                         "second return overwrote the first return date")


# ============================ module checks ===============================
class TestModule(unittest.TestCase):

    def test_exception_classes_exist(self):
        for name in ("NotFound", "MemberSuspended", "ToolUnavailable",
                     "CertificationRequired", "BorrowingLimitReached", "AlreadyReturned"):
            self.assertTrue(hasattr(app, name), f"missing exception class {name}")

    def test_borrowing_limit_set(self):
        self.assertIsInstance(app.BORROWING_LIMIT, int)
        self.assertGreater(app.BORROWING_LIMIT, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
