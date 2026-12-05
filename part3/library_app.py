"""
Greenfield Tool Library: Part 3 starter file.

Fill in every function. Do not rename anything in this file; the grading tests import these
names directly. Read the Part 3 section of the handout for the full specification.
"""
from datetime import date, datetime, timedelta
from decimal import Decimal

import mysql.connector

# Set this to the borrowing limit in your team's memo.
BORROWING_LIMIT = 4

# Graduate students only: a string that makes find_members_unsafe return every member.
INJECTION_PAYLOAD = ""


class LibraryError(Exception):
    """Base class for every business-rule error."""


class NotFound(LibraryError):
    pass


class MemberSuspended(LibraryError):
    pass


class ToolUnavailable(LibraryError):
    pass


class CertificationRequired(LibraryError):
    pass


class BorrowingLimitReached(LibraryError):
    pass


class AlreadyReturned(LibraryError):
    pass


def before_insert_hook():
    """Does nothing. Graduate students: call this in checkout_tool right before the INSERT."""
    pass


def find_members(conn, name_fragment):
    """Return [(member_id, first_name, last_name, email), ...] for members whose first or last name
    contains name_fragment, ignoring case, sorted by member_id."""

    members = []
    cursor = None

    # Wrapped logic in try/except/finally to ensure rollback and cursor closure
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT member_id, first_name, last_name, email FROM `member` "
            "WHERE LOWER(first_name) LIKE LOWER(%s) OR LOWER(last_name) LIKE LOWER(%s) "
            "ORDER BY member_id",
            
            # Search both columns for the name fragment
            (f'%{name_fragment}%', f'%{name_fragment}%') #https://www.cyberangles.org/blog/using-like-in-a-cursor-query-with-a-parameter-in-python-django/
        )

        # Fetch all matching members
        members = cursor.fetchall()

        # Commit the transaction and return the list of members
        conn.commit()
        return members

    # In case of any exception, rollback the transaction and re-raise the exception
    except Exception:
        conn.rollback()

        raise
    # Ensure the cursor is closed in the finally block to avoid open paths
    finally:
        if cursor is not None:
            cursor.close()

def member_history(conn, member_id):
    """Return [(checkout_id, tool_name, checkout_date, due_date, return_date, late_fee), ...] sorted by
    checkout_date, then checkout_id. Raise NotFound if the member does not exist."""

    history = []

    cursor = None

    # Wrapped logic in try/except/finally to ensure rollback and cursor closure
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT member_id, first_name, last_name, email FROM `member` "
            "WHERE member_id = %s", (member_id,))

        #1. Member exist: "Raise NotFound if the member does not exist."
        member = cursor.fetchone()
        if not member:
            raise NotFound()

        #2. Get history
        cursor.execute(
            "SELECT `c`.checkout_id, `t`.name, `c`.checkout_date, `c`.due_date, `c`.return_date, `c`.late_fee FROM `checkout` `c`"
            " JOIN `tool` `t`"
            " ON `c`.tool_id=`t`.tool_id"
            " WHERE `c`.member_id = %s"
            " ORDER BY `c`.checkout_date, `c`.checkout_id",
            (member_id,)
        )

        # Fetch all matching history records
        history = cursor.fetchall()

        # Commit the transaction and return the history
        conn.commit()
        return history
    
    except Exception:
        conn.rollback()
        raise  
    finally:
        if cursor is not None:
            cursor.close()


def checkout_tool(conn, member_id, tool_id, staff_id, checkout_date):
    """Check out a tool and return the new checkout_id. See the handout for the checks and their order."""
    cursor = None

    # Wrapped logic in try/except/finally to ensure rollback and cursor closure
    try:
        cursor = conn.cursor()

        # 1. NotFound if the member, tool, or staff member does not exist.
        cursor.execute("SELECT member_id FROM `member` WHERE member_id = %s", (member_id,))
        if not cursor.fetchone():
            raise NotFound()

        # 1.2 Check if tool exists
        cursor.execute("SELECT tool_id FROM `tool` WHERE tool_id = %s", (tool_id,))
        if not cursor.fetchone():
            raise NotFound()

        # 1.3 Check if staff exists
        cursor.execute("SELECT staff_id FROM `staff` WHERE staff_id = %s", (staff_id,))
        if not cursor.fetchone():
            raise NotFound()
        
        # 2. MemberSuspended if the member's status is suspended.
        cursor.execute("SELECT status FROM `member` WHERE member_id = %s", (member_id,))
        if cursor.fetchone()[0] == "suspended":
            raise MemberSuspended()

        # 3. ToolUnavailable if the tool is in needs_repair or retired condition, or is already checked out.
        cursor.execute("SELECT tool_condition FROM `tool` WHERE tool_id = %s", (tool_id,))
        tool_condition = cursor.fetchall()[0][0]
        if tool_condition in ("needs_repair", "retired"):
            raise ToolUnavailable()
        
        # 3.2 Finds if already checked out
        cursor.execute("SELECT return_date FROM `checkout` WHERE tool_id = %s", (tool_id,))
        values = cursor.fetchall()
        if (None,) in values:
            raise ToolUnavailable
        
        # 4. CertificationRequired if the tool's category requires certification and the member is not certified for it.
        cursor.execute("SELECT category_id FROM `tool` WHERE tool_id = %s", (tool_id,))
        category_id = cursor.fetchone()[0]

            # Checking certification requirement and max loan days for the category
        cursor.execute(
            "SELECT requires_certification, max_loan_days " \
            "FROM `category` WHERE category_id = %s", (category_id,))
        requires_certification, max_loan_days = cursor.fetchone()

        # Given there is a certification requirement, check if the member is certified for the category
        if requires_certification:
            cursor.execute("SELECT COUNT(*) FROM `certification` WHERE member_id = %s AND category_id = %s", (member_id, category_id))
            if cursor.fetchone()[0] == 0:
                raise CertificationRequired()
            
        # 5. BorrowingLimitReached if the member already has BORROWING_LIMIT or more tools checked out.
        cursor.execute("SELECT COUNT(*) FROM `checkout` WHERE member_id = %s AND return_date IS NULL", (member_id,))
        if cursor.fetchone()[0] >= BORROWING_LIMIT:
            raise BorrowingLimitReached()


        # Insert the new checkout record and return the new checkout_id.
        cursor.execute(
            "INSERT INTO `checkout` (member_id, tool_id, staff_id, checkout_date, due_date) "
            "VALUES (%s, %s, %s, %s, %s)",
            (member_id, tool_id, staff_id, checkout_date, checkout_date + timedelta(days=max_loan_days))
        )

        # Generate checkout ID with autoincrement based on the last inserted row ID
        checkout_id = cursor.lastrowid

        # Commit the transaction and return the new checkout_id
        conn.commit()
        return checkout_id
    
    except Exception:
        conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()


def return_tool(conn, checkout_id, return_date):
    """Record a return, store the late fee, and return the fee as a Decimal."""
   
    fee = Decimal("0.00")

    cursor = None

    # Wrapped logic in try/except/finally to ensure rollback and cursor closure
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT checkout_id, member_id, tool_id, due_date, return_date FROM `checkout` "
            "WHERE checkout_id = %s", (checkout_id,)
        )

        # Fetch the checkout record for the given checkout_id
        checkout = cursor.fetchone()

        #Raise NotFoundif the checkout does not exist and AlreadyReturned if it already has a return date.
        if not checkout:
            raise NotFound()
        if checkout[4]:  # return_date is not None
            raise AlreadyReturned()

        # Normalize return_date to a date object if it's a datetime
        if isinstance(return_date, datetime):
            return_date = return_date.date()

        # Calculate the number of days late
        days_late = (return_date - checkout[3]).days
        cursor.execute(
            #https://www.geeksforgeeks.org/sql/sql-subquery/
            "SELECT daily_late_fee FROM `category` WHERE category_id = (SELECT category_id FROM tool WHERE tool_id = %s)", (checkout[2],)
        )

        # Fetch the daily late fee for the tool's category
        daily_fee = cursor.fetchone()[0]

        # Calculate the late fee based on the number of days late and the daily fee
        fee = Decimal(str(max(0, days_late))) * daily_fee

        # Update the checkout record with the return date and calculated late fee
        cursor.execute(
            "UPDATE `checkout` SET return_date = %s, late_fee = %s WHERE checkout_id = %s",
            (return_date, fee, checkout_id)
        )  

        # Commit the transaction and return the calculated late fee
        conn.commit()
        return fee

    except Exception: #Check for exception message requirement according to the rubric
        conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()



def find_members_unsafe(conn, name_fragment):
    """Graduate students only: same as find_members, but vulnerable to SQL injection on purpose."""
    raise NotImplementedError
