https://github.com/VersatileVariable/DatabaseManagementSystemsProject
Usage occured on October 17 and 18.
￼
Gemini Usage:
Context:
Originally, we tried to parse the data with a Google Sheet. The first question we asked AI was to understand the proper way to convert date formats. We meant for it to be contextualization, but it gave us the answer without having prompted for it. We already had a python script (which we had done by hand, only using ChatGPT for debugging, see log at end of document) that had an answer of 69. The AI response, however, was 62. Because the answers were different, we investigated what was resulting in two different answers. We ended up not using the Google Sheet and relying only on the python scripts, which is why that chat log was not submitted. But, given that the number of 62 came from that chat history, we should have included it, which was our error. Below is a screenshot of the query. All other queries from this log were related to parsing through the data using a google spreadsheet, which we decided to abandon because the python scripts seemed more promising. However, we can provide the remainder of that chat query if necessary.
￼

The full Gemini chat (the new log that we started when moving from the spreadsheet idea to fixing the python scripts) is pasted in screenshots below, but this is the link to the actual log: https://share.gemini.google/20MDyJq96m8w

Gemini was used in the spirit of checking answers. The final answer to Q3 was never copy/pasted or otherwise pulled from AI. It was left blank until we could understand and produce a genuine output. We were initially planning to use our value of 69, until we were able to de-bug and identify the missing null case. Doing so produced 62 by our own methods. We submitted 62 as our answer, but only because that was what we produced through a script that we felt was accurate, not because it was what AI said.

This question was put into AI for context. At this point, we had already received the answer from the earlier chat log (which we unintentionally omitted because that chat log had been for the Google Spreadsheet, which we had abandoned in favor of the scripts). My partner was trying to create a new, clean chat log, and tried supplying the question only to give it context. However, in supplying the question and not adding any additional rules, the AI thought it was supposed to answer it, and so it did. We have now learned to explicitly deliver the AI Policy at the start of any chat history and state that it is not allowed to deliver any answers, so as to not violate academic integrity.
￼
The chat continued with me inquiring to understand the logic error so that we could debug the code if it seemed appropriate.
￼
￼
It then explained its thoughts on the logic error and provided additional context. 
￼
￼
Having this information allowed us to understand and identify where we had gone wrong in our own thought process, then write our own code to fix our script. After we added the error checking for null entries, our code returned 62. As mentioned above, as we identified this number through our own means, we were confident in 62 being the correct answer and because we identified that value through our own code, we submitted that as our own answer.
￼

ChatGPT Usage:
BRIEF SUMMARY:
What was asked and What was Done with the Answer: 
A variety of debugging questions as I was working through scripts to process the CSV data. I used GeeksForGeeks to learn the libraries I needed to use, then when I ran into issues, I would ask ChatGPT to help explain why I was going wrong. I haven't used Python much, so most of this was beginner de-bugging as I was learning how to use the various libraries.
I asked it --> What I learned + what I did:
* Why my whitespace stripping wasn't working --> I just needed to append .strip to row[4].lower so it would edit the stored string value
* Why my append was only adding one value instead of multiple --> I figured out the error on my own, ChatGPT didn't have the right advice
* Why variables were being parsed by letter, not variable --> I needed to wrap the string in a one-item list
* Why I couldn't compare two variables --> I needed to index, despite thinking I had isolated the variable on its own
* Why the index was claiming to be out of range --> I was mistaken in my indexing so had to update the counting
* Why it only recorded one instance instead of multiple identical rows --> I apparently had combined the email and id in one string, so the comparison only found the exact string once
* Why my datetime comparison wasn't working --> I apparently was trying to compare string datetime with seconds.

After having spoken about properly using AI without violating Academic Integrity, I recognize that I also should have included in the first chat message that it was not allowed to provide any answers whatsoever. 

TRANSCRIPT:
Me:
I am using this code to lowercase and remove the trailing whitespaces of entries in my csv file. Why is it not actually removing whitespaces?

 for row in rows:
        updated = row[4].lower()
        updated.strip(" ")

        print(updated)

ChatGPT:
Strings are immutable, so strip() returns a new string. Your code calls it but discards the result.
To remove trailing whitespace, assign the result:

for row in rows:
    updated = row[4].lower().rstrip()
    print(updated)

rstrip() removes whitespace at the end, including spaces and tabs. Use .strip() instead if you want to remove whitespace from both ends.

Me:
Why is only one value getting added to the updated list? It should have each row, but it only prints the value from one row. 

 for row in rows:
        updated = row[4].lower().strip(" ")
        updatedRows.append(updated)

ChatGPT:
That loop should append one value to updatedRows for every row it processes. If you’re only seeing one value, check that updatedRows is initialized before the loop and that you print the list after the loop:

updatedRows = []

for row in rows:
    updatedRows.append(row[4].lower().strip())

print(updatedRows)

If you print updated after the loop, you’ll see only its final value. Also, .strip() with no argument removes whitespace such as spaces and tabs from both ends.

Me:
I got that working, I was just using the wrong variable it turns out. But now when all of it is added to the csv, it is all parsed by comma so only one letter per field. How do I fix that? This is what I had.

with open(updatefilename, 'w') as updatedcsvfile:
    writer = csv.writer(updatedcsvfile)
    writer.writerows(updatedRows)

ChatGPT:
writerows() expects each item to be a row. Since each item in updatedRows is a string, Python treats its characters as separate fields.
Wrap each string in a one-item list:

with open(updatefilename, "w", newline="") as updatedcsvfile:
    writer = csv.writer(updatedcsvfile)
    writer.writerows([value] for value in updatedRows)

That writes each value in its own row, in a single column.

Me:
I know this value is present in the csv file, why is it stating 0?

for row in rows:
        if row == 'michael.clark373@gmail.com':
            row_quantity = row_quantity + 1
            
    print(row_quantity)

ChatGPT:
csv.reader returns each row as a list of fields, so row isn’t equal to the email string. Since you previously accessed the email with row[4], compare that field instead:

row_quantity = 0

for row in rows:
    if row[4].strip().lower() == "michael.clark373@gmail.com":
        row_quantity += 1

print(row_quantity)

.strip().lower() also handles extra surrounding whitespace and capitalization differences.

Me:
Why is count out of range?

import csv

filename = "CSVs/members.csv"
updatefilename = "cleaned_members.csv"
fields = []
csv_rows = []
rows, cols = (372, 2)
updatedRows = [[0]*cols]*rows

with open (filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)

    fields = next(csvreader)
    for row in csvreader:
        csv_rows.append(row)

    print("Row quantity: %d" % csvreader.line_num)

    count = 0
    for row in csv_rows:
        updated = row[3].lower().strip(" ")
        id = row[0]

        updatedRows[0][count] = updated
        updatedRows[1][count] = id
        count = count + 1
…

ChatGPT:
updatedRows has 372 rows, each with only 2 slots. So when count reaches 2, updatedRows[0][count] is out of range.
You likely want each CSV record to become one output row with two fields: the cleaned value and the ID. Build those rows with append():

updatedRows = []

for row in csv_rows:
    updated = row[3].lower().strip()
    member_id = row[0]
    updatedRows.append([updated, member_id])

Then write them with writer.writerows(updatedRows). This also avoids [[0] * cols] * rows, which makes every row refer to the same inner list.

Me:
This seems to only record one occurence, though I believe it is supposed to discover multiple. Why is this?

from collections import Counter
import csv

filename = "cleaned_members.csv"

fields = []
rows = []

with open (filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)

    fields = next(csvreader)
    for row in csvreader:
        rows.append(row)

    print("Row quantity: %d" % csvreader.line_num)

    count = list(set(i for j in rows for i in j))
    print(str(count))

    already_discovered = []
    dup_values = []
    for row in rows:
        if row not in already_discovered:
            quantity = rows.count(row)

            dup_values.append([row, quantity])
            already_discovered.append(row)

    print(dup_values)
…
Worked for 7s


ChatGPT:
Your loop treats a whole row as the value to compare. It counts repeated identical rows only; if the same email appears with a different ID, those rows are different. It also adds rows with a count of 1 to dup_values.
Since your cleaned file puts the email in column 0, count that field and keep only values that appear more than once:

email_counts = Counter(row[0].strip().lower() for row in rows)

dup_values = [
    [email, quantity]
    for email, quantity in email_counts.items()
    if quantity > 1
]

print(dup_values)

If you meant to find duplicate entire rows, count tuples instead:

row_counts = Counter(tuple(row) for row in rows)
dup_values = [[row, quantity] for row, quantity in row_counts.items() if quantity > 1]


Me:
This is an example of the dataset that I have:

"['robert.anderson34@hotmail.com', '2218']"
"['sharon.allen68@gmail.com', '1948']"
"['john.rivera190@outlook.com', '1889']"
"['carlos.jackson157@proton.me', '2215']"
"['jason.wilson131@hotmail.com', '2166']"
"['sharon.garcia499@yahoo.com', '2463']"
"['omar.ramirez809@proton.me', '1985']"
"['brian.moore935@yahoo.com', '1992']"
"['laura.kim504@icloud.com', '2111']"
Worked for 8s


ChatGPT:
Those examples suggest each CSV line contains one text field holding a string that looks like a Python list. So csv.reader likely returns a row like:

["['robert.anderson34@hotmail.com', '2218']"]

That means row[0] is the whole string, not just the email. You can parse that string with ast.literal_eval and then count its first item:

import ast
from collections import Counter

records = [ast.literal_eval(row[0]) for row in rows]
email_counts = Counter(record[0].strip().lower() for record in records)

duplicates = [
    [email, quantity]
    for email, quantity in email_counts.items()
    if quantity > 1
]

print(duplicates)

For future files, write each record as two CSV fields—email and ID—instead of writing the string representation of a list.

Me:
I’m working on datetime conversions to be able to see if a time happened before it was supposed to. I have this data and this code. Can you help me identify why it is not working?

2024-01-01 00:00:00,2024-01-25 00:00:00
2024-05-30 00:00:00,2024-05-30 00:00:00

import csv
from datetime import datetime

filename = "cleaned_dates.csv"
rows = []
aggregate = 0

with open (filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)

    fields = next(csvreader)
    for row in csvreader:
        rows.append(row)

    for row in rows:
        print(row[0])
        print("\n")
        print(row[1])

        out_date = datetime.datetime.strptime(row[0], "%S")
        back_date = datetime.datetime.strptime(row[1], "%S")
        
        if (back_date - out_date) < 0:
            aggregate += 1
            
   # print("Number of occurences in which dates are off:")
   # print(aggregate)
…
Worked for 7s


ChatGPT:
There are three issues:
1. from datetime import datetime imports the datetime class, so call datetime.strptime(...), not datetime.datetime.strptime(...).
2. "%S" matches only seconds. Your timestamps need "%Y-%m-%d %H:%M:%S".
3. Your sample has no header, so fields = next(csvreader) skips the first data row.
Here’s a corrected version that counts rows where the second timestamp is earlier than the first:

import csv
from datetime import datetime

filename = "cleaned_dates.csv"
aggregate = 0
date_format = "%Y-%m-%d %H:%M:%S"

with open(filename, "r", newline="") as csvfile:
    csvreader = csv.reader(csvfile)

    for row in csvreader:
        first_date = datetime.strptime(row[0], date_format)
        second_date = datetime.strptime(row[1], date_format)

        if second_date < first_date:
            aggregate += 1

print("Number of occurrences where the second date is earlier:", aggregate)

With the two sample rows shown, the count is 0: the second date is later in the first row and equal in the second. If your file does have a header, keep next(csvreader) to skip it.








PART 3 -----

Nov. 26: https://claude.ai/share/9f9b7878-fa39-41c3-95cf-2de87e33a527

Tool: Claude

Purpose: test was still failing after adding logic, after I realized my exception block caught an exception and never reraised it.


Prompt: 
Remember you can only use AI assistants to explain concepts, interpret error messages, and help debug. You may not submit AI-generated designs, queries, or code you do not understand. Record any AI use in AI_LOG.md: the date, the tool, what you asked, and what you did with the answer.

why does this fail?

def return_tool(conn, checkout_id, return_date):
    """Record a return, store the late fee, and return the fee as a Decimal."""
   
    fee = Decimal("0.00")

    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT checkout_id, member_id, tool_id, due_date, return_date FROM `checkout` "
            "WHERE checkout_id = %s", (checkout_id,)
        )

        checkout = cursor.fetchone()

        #Raise NotFound if the checkout does not exist and AlreadyReturned if it already has a return date.
        if not checkout:
            raise NotFound()
        if checkout[4]:  # return_date is not None
            raise AlreadyReturned()

        days_late = return_date - checkout[3]
        cursor.execute(
            #https://www.geeksforgeeks.org/sql/sql-subquery/
            "SELECT daily_late_fee FROM `category` WHERE category_id = (SELECT category_id FROM tool WHERE tool_id = %s)", (checkout[2],)
        )
        conn.commit()
        
        daily_fee = cursor.fetchone()[0]
        
        fee = Decimal(str(max(0, days_late)) * daily_fee) #x = late fee per day, replace with actual value  
        return fee

    except Exception: #check for exception message req
        conn.rollback()
    finally:
        cursor.close()

FAIL  return_tool raises NotFound: AssertionError: expected NotFound


Response:

Why it fails

NotFound does get raised. Your own except block then catches it and throws it away.

python
except Exception:
    conn.rollback()

NotFound is a subclass of Exception, so this block catches it. It rolls back and then doesn't re-raise anything. The finally runs, and the function ends without a return, so it returns None. The test expected the exception to reach it, and it never does. AlreadyReturned gets swallowed the same way.

How to fix it: after cleaning up in an except block, you need to let the exception keep going. In Python, a bare raise inside an except block re-raises the exception that's currently being handled. Your rollback still happens, and the caller still sees the error.

Other bugs you'll hit next

Because every exception is swallowed, these are hidden right now:

days_late isn't a number. Subtracting two date objects gives a timedelta, not an integer, and max(0, timedelta) raises a TypeError. Look at what attribute a timedelta has for its number of days.
The parentheses in the fee line are wrong. Decimal(str(max(0, days_late)) * daily_fee) works out str(...) * daily_fee first, and a string times a Decimal is a TypeError. Look at which part should become a Decimal before you multiply.
Nothing is written to the database. The docstring says "record a return, store the late fee," but the function only runs two SELECTs. It never updates the checkout row with the return date or the fee.
conn.commit() is in an odd spot. Committing after a SELECT does nothing useful. The commit belongs after the write in point 3, once everything has succeeded.

A tip that would have shown all of this sooner: while debugging, temporarily print the exception or re-raise it in the except block. That way the real error shows up instead of a silent None.


December 3, 2026
Tool: ChatGPT
Purpose: General debugging and questioning based on debugging output

Me:
I am working on a project for my databases course. You are only allowed to help me as a TA in rubber duck style. You are NOT allowed to do the project for me.

This is my professor's AI Policy in terms of this project. Do NOT allow me to ask anything that violates it, and do not violate it yourself:

You may use AI assistants to explain concepts, interpret error messages, and help debug. You may not submit AI-generated designs, queries, or code you do not understand. Record any AI use in AI_LOG.md: the date, the tool, what you asked, and what you did with the answer.

The final exam includes closed-note questions that use this project's schema. Students who did their own work will find them familiar; the log is a record of how you learned it.

ChatGPT:
Absolutely. I’ll act as a TA and rubber duck: I can explain database concepts, help you interpret errors, ask questions, and give hints as you work through your own designs and queries. I won’t do the project for you or provide work for you to submit without understanding it.

I’ll also help you recognize when a request may conflict with your professor’s policy and remind you to record your AI use in AI_LOG.md, including the date, tool, what you asked, and what you did with the answer.

What are you working on first?

Me:
Well, I'm working on this statement, and I've identified that the commented out part causes an error when it runs. I've tried multiple variations of these syntax, and haven't found one that works yet.

cursor.execute(
        "SELECT c.checkout_id, c.checkout_date, c.due_date, c.return_date, c.late_fee FROM checkout c"
        #"JOIN tool t"
        #"ON c.tool_id=t.tool_id"
        "WHERE member_id = %s", (member_id,)
    )

ChatGPT:
You’ve narrowed it down well. One thing to investigate is how Python combines the quoted strings before sending the query to the database.

Adjacent string literals are joined exactly as written. For example:

"FROM checkout"
"WHERE member_id = %s"

becomes:

FROM checkoutWHERE member_id = %s
Look at the boundaries between your FROM, JOIN, ON, and WHERE strings: where would SQL need spaces? You can also print the assembled query before executing it to see exactly what the database receives.

After you fix that, consider whether member_id should be qualified with a table alias once you join the tables. If it still fails, share the exact error message and your updated attempt, and we can work through it together.

Remember to record this exchange in AI_LOG.md, including what you tried after receiving the hint.

Me:
Can you help me understand this error? I'm trying to test a function, and I believe the issue is with the member_id I'm passing in. I have an int, but it seems to not like it?

Traceback (most recent call last):
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/julias_testers.py", line 19, in <module>
    checkoutTool = app.checkout_tool(conn, 1873, 237, 1, '2026-06-28')
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/library_app.py", line 133, in checkout_tool
    cursor.execute("SELECT status FROM member WHERE member_id = %s", (member_id))
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/cursor_cext.py", line 328, in execute
    prepared = self._connection.prepare_for_mysql(params)
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/connection_cext.py", line 957, in prepare_for_mysql
    raise ProgrammingError(
    ...<2 lines>...
    )
mysql.connector.errors.ProgrammingError: Could not process parameters: int(1873), it must be of type list, tuple or dict

ChatGPT:
Yes—the error involves member_id, but the integer itself is fine. The issue is the container that cursor.execute() expects for its parameters.

Look closely at this part of your call:

(member_id)

In Python, parentheses around a single value don’t automatically make it a tuple; (1873) is still an integer. The error says the connector expected a list, tuple, or dictionary, but received an int.

Compare that with the parameter you used in your earlier query:

(member_id,)

What do you think the comma changes? Try checking the type of each expression in Python, then see whether applying that observation to your function resolves the error.

Remember to record what you asked and what you did with the explanation in AI_LOG.md.

Me:
Oh, yeah I was just missing some comma values. That was an oversight. Can you help clarify this as well?

Traceback (most recent call last):
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/julias_testers.py", line 19, in <module>
    checkoutTool = app.checkout_tool(conn, 1873, 237, 1, '2026-06-28')
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/library_app.py", line 155, in checkout_tool
    cursor.execute("SELECT category_id FROM tool WHERE tool_id = %s", (tool_id,))
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/cursor_cext.py", line 315, in execute
    self._connection.handle_unread_result()
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/connection_cext.py", line 1121, in handle_unread_result
    raise InternalError("Unread result found")
mysql.connector.errors.InternalError: Unread result found

ChatGTP:
This error means a previous query returned results that haven’t all been read before this next cursor.execute() ran. The query on line 155 is where the connector noticed the problem; it may not be the query that caused it.

Think of a SELECT as producing a set of rows. Before issuing another query on an unbuffered cursor, those results generally need to be consumed. For example, fetchone() reads one row; it doesn’t necessarily read every row a query returned.

I’d start by looking at the SELECT statements earlier in checkout_tool:

After each execute(), do you call a fetch method?
If you use fetchone(), could that query return more than one row?
Is there a branch where the function continues without fetching the result at all?
If you share the code between the earlier query and line 155, we can trace which result is still unread together. Include the fix and what you learned in your AI_LOG.md entry.

Me:
So the issue is with this part:

cursor.execute("SELECT return_date FROM checkout WHERE tool_id = %s", (tool_id,))
    if cursor.fetchone() == None:
        cursor.close()
        conn.rollback()
        raise ToolUnavailable

I was trying to look through the checkouts and see if there were any with the tool_id that hadn't yet been returned, because that would mean it is still out. But I guess there are multiple checkouts with the tool_id, so what I really need to do is find the most recent one, and evaluate that one I think?

ChatGPT:
You’re right that there may be multiple checkout rows for the same tool, and fetchone() only reads one of them. That can leave rows unread when you run the next query.

There’s also a distinction in what your condition checks: cursor.fetchone() returns a row, or None if there are no more rows. A row whose return_date is SQL NULL is still a row—it isn’t the same thing as fetchone() returning None.

Finding the most recent checkout is one possible approach, but consider a simpler question first:

Can you ask the database for checkouts for this tool that have no return date, rather than retrieving every checkout and examining dates in Python?

Think about how SQL tests for NULL, and what receiving a matching row would tell you about availability. Also consider how you’ll ensure the query’s results are fully consumed before your next query.

What would your revised query and condition look like? Remember to record the discussion and what you do with it in AI_LOG.md.

Me:
I thought None represented NULL?

ChatGPT:
Yes! When MySQL Connector returns a SQL NULL value to Python, it represents that value as None. Your understanding is right.

The subtlety is that fetchone() returns a row, usually as a tuple. For a query that selects just return_date, the results might look like this:

Database result	What fetchone() returns
One row with a NULL return date	(None,)
One row with a return date	A tuple containing that date
No matching row	None
So in your condition, cursor.fetchone() == None asks whether there was a row at all, not whether the return date inside the row was NULL.

Given that distinction, how might you check the value inside a fetched row? And if you filter for NULL in the SQL query, what would the presence of a row tell you?

Me:
So it should really be this?

  cursor.execute("SELECT return_date FROM checkout WHERE tool_id = %s", (tool_id,))
    if cursor.fetchall() == (None,):
        cursor.close()
        conn.rollback()
        raise ToolUnavailable

ChatGPT:
You’re getting closer: (None,) represents one row with a NULL return date. But fetchall() returns a list of rows, not a single row.

For example, imagine the tool has two checkout records, one returned and one still out. The result could look like:

[(some_date,), (None,)]

So comparing the whole result to (None,) won’t detect that unreturned checkout. Using fetchall() does, however, consume all the results, which addresses the earlier unread-result error.

Think through these two questions:

If you keep this query, how could you examine each row’s return_date for None?
Alternatively, if the SQL query returns only rows where return_date is NULL, what would an empty versus a nonempty result list mean?
Try whichever approach makes more sense to you, and I can check your reasoning. Don’t forget to update AI_LOG.md with what you learned and tried.

Me:
So then how about this?

cursor.execute("SELECT return_date FROM checkout WHERE tool_id = %s", (tool_id,))
    values = cursor.fetchall()
    if (None,) in values:
        cursor.close()
        conn.rollback()
        raise ToolUnavailable
Yes, this matches the approach you described. Since you’re selecting only return_date, each result row is a one-item tuple. If any row contains SQL NULL, it will appear as (None,), so your condition detects an unreturned checkout.

fetchall() also consumes the query results, which should prevent the unread-result error from this particular query. If there are no checkout records, values will be empty and the condition will be false.

A useful test would be to try a tool with no checkout history, one with only returned checkouts, and one with an unreturned checkout. What behavior do you expect in each case?

Remember to add what you tried and learned to AI_LOG.md.

Me:
Can you explain this error to me?

Traceback (most recent call last):
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/connection_cext.py", line 354, in _open_connection
    self._cmysql.connect(**cnx_kwargs)
    ~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^
_mysql_connector.MySQLInterfaceError: Can't connect to MySQL server on '127.0.0.1:3306' (61)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/julias_testers.py", line 10, in <module>
    conn = mysql.connector.connect(**DB_CONFIG, autocommit=False)
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/pooling.py", line 322, in connect
    return CMySQLConnection(*args, **kwargs)
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/connection_cext.py", line 142, in __init__
    self.connect(**kwargs)
    ~~~~~~~~~~~~^^^^^^^^^^
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/abstracts.py", line 1604, in connect
    self._open_connection()
    ~~~~~~~~~~~~~~~~~~~~~^^
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/connection_cext.py", line 360, in _open_connection
    raise get_mysql_exception(
        err.errno, msg=err.msg, sqlstate=err.sqlstate
    ) from err
mysql.connector.errors.DatabaseError: 2003 (HY000): Can't connect to MySQL server on '127.0.0.1:3306' (61)
juliaholzbach@Julias-MacBook-Pro-2 DatabaseManagementSystemsProject %

ChatGPT:
Your program is trying to connect to MySQL on your own computer at 127.0.0.1, port 3306, but the connection was refused. It fails while opening the connection, before your test function or SQL queries run.

The most common explanation is that the MySQL server isn’t running, though it could also be running on a different port or on a different machine than the one in DB_CONFIG.

To narrow it down on your Mac, try this in Terminal:

lsof -nP -iTCP:3306 -sTCP:LISTEN

This checks whether a program is listening for connections on port 3306. If it prints nothing, that supports the idea that nothing is accepting connections there. If it shows a process, share the output and we can investigate further.

How do you normally start or connect to the database for this project—for example, through MySQL Workbench, Docker, or a school server? That will help us figure out the appropriate next step.

Remember to record the error you asked about and what you try in AI_LOG.md.

Me:
It printed nothing


ChatGPT:
That means nothing is listening for TCP connections on port 3306 on your Mac right now. It’s consistent with MySQL being stopped, though it could also be running on another port or on another machine.

For this project, do you normally run MySQL locally, use Docker, or connect to a school server? And has this same connection worked before? That will help us find the right way to get it running or check the connection settings.

Me:
Can you explain this error to me?

Traceback (most recent call last):
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/julias_testers.py", line 24, in <module>
    checkoutTool = app.checkout_tool(conn, 1873, 237, 1, '2026-06-28')
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/library_app.py", line 153, in checkout_tool
    cursor.execute("SELECT category_id FROM tool WHERE tool_id = %s", (tool_id,))
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/cursor_cext.py", line 315, in execute
    self._connection.handle_unread_result()
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
  File "/Library/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages/mysql/connector/connection_cext.py", line 1121, in handle_unread_result
    raise InternalError("Unread result found")
mysql.connector.errors.InternalError: Unread result found

ChatGPT:
This is the same “Unread result found” error we discussed earlier: a previous query returned results that the connector hasn’t finished reading. Line 153 is where the connector notices the problem, so the SELECT category_id query itself may be fine.

Since execution reached checkout_tool, it appears your program successfully connected to the database this time.

Earlier, you used fetchall() to consume the checkout query’s results. If that code is still in place, look at the other queries that execute before line 153, including any conditional branches:

Does each SELECT have its results fetched before the next execute()?
If you used fetchone(), could that query return more than one row?
Could a condition skip fetching a result?
Could you share the part of checkout_tool leading up to line 153? We can trace the queries together and identify which one is leaving a result unread. Remember to log what you ask and try in AI_LOG.md.

Me:
This is the code - but I do close it?

#finds if already checked out
    cursor.execute("SELECT return_date FROM checkout WHERE tool_id = %s", (tool_id,))
    values = cursor.fetchall()
    if (None,) in values:
        cursor.close()
        conn.rollback()
        raise ToolUnavailable

ChatGPT:
In this snippet, fetchall() consumes the results, so this query alone shouldn’t leave unread rows. Also, cursor.close() only runs inside the if, when an unreturned checkout is found and ToolUnavailable is raised. Otherwise, execution continues with the cursor open.

Keeping the cursor open to run another query is fine. The thing to investigate is whether another query before line 153 leaves results unread.

Could you share the rest of the function up to and including line 153? In particular, we can look at each execute() and its corresponding fetch.

Me:
Remember you are only supposed to be rubber duck ta. def checkout_tool(conn, member_id, tool_id, staff_id, checkout_date):
    """Check out a tool and return the new checkout_id. See the handout for the checks and their order."""
    cursor = conn.cursor()

    # 1. NotFound if the member, tool, or staff member does not exist.
    cursor.execute("SELECT member_id FROM member WHERE member_id = %s", (member_id,))
    if not cursor.fetchone():
        cursor.close()
        conn.rollback()
        raise NotFound()

    cursor.execute("SELECT tool_id FROM tool WHERE tool_id = %s", (tool_id,))
    if not cursor.fetchone():
        cursor.close()
        conn.rollback()
        raise NotFound()

    cursor.execute("SELECT staff_id FROM staff WHERE staff_id = %s", (staff_id,))
    if not cursor.fetchone():
        cursor.close()
        conn.rollback()
        raise NotFound()
    
    # 2. MemberSuspended if the member's status is suspended.
    cursor.execute("SELECT status FROM member WHERE member_id = %s", (member_id,))
    if cursor.fetchone()[0] == "suspended":
        cursor.close()
        conn.rollback()
        raise MemberSuspended()

    # 3. ToolUnavailable if the tool is in needs_repair or retired condition, or is already checked out.
    tool_conditions = ["needs_repair", "retired"]
    tool_condition = cursor.execute("SELECT tool_condition FROM tool WHERE tool_id = %s", (tool_id,))
    if tool_condition in tool_conditions:
        cursor.close()
        conn.rollback()
        raise ToolUnavailable()
    
    #finds if already checked out
    cursor.execute("SELECT return_date FROM checkout WHERE tool_id = %s", (tool_id,))
    values = cursor.fetchall()
    if (None,) in values:
        cursor.close()

ChatGPT: 
You’re right—I’ll stick to hints and questions so you can work it out.

Compare these two parts of your function:

cursor.execute("SELECT status FROM `member` WHERE member_id = %s", (member_id,))
if cursor.fetchone()[0] == "suspended":

tool_condition = cursor.execute("SELECT tool_condition FROM `tool` WHERE tool_id = %s", (tool_id,))
if tool_condition in tool_conditions:

In the first, what operation reads the row returned by the SELECT? In the second, are you reading the result row, or assigning the return value of execute() to tool_condition?

Trace what happens after that second SELECT when the condition is false. Which operation comes next, and have you consumed the result of the condition query before you reach it?

Your checkout query’s fetchall() does read its results, so look just before that query for the issue. After you try a change, feel free to share your reasoning and updated code. Remember to record what you asked and tried in AI_LOG.md.

Me:
Can you explain this error to me?

 File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/library_app.py", line 184, in checkout_tool
    (member_id, tool_id, staff_id, checkout_date, checkout_date + timedelta(days=7))
                                                  ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~
TypeError: can only concatenate str (not "datetime.timedelta") to str

ChatGPT:
The error says checkout_date is a string, but timedelta(days=7) represents a span of time. Python can’t add a time span directly to text.

In your earlier test call, you passed the date as '2026-06-28'. The quotes make it a string, even though it looks like a date.

Think about what needs to happen before you can add seven days:

Convert the text into a Python date or datetime value.
Add the timedelta to that value.
What type does your project handout say checkout_date should be? If it’s supposed to accept a string, you could look into datetime.strptime() and the format codes for a year, month, and day. If it’s supposed to accept a date object, consider what you need to change in your test call.

Remember to record what you asked and how you used the explanation in AI_LOG.md.

Me:
I see this in my notes regarding dates:


Rules for every function
Each function receives an open connection conn as its first argument. Do not open or close connections yourself.
Use parameterized queries (%s placeholders) for every query.
Finish every transaction before returning: conn.commit() on success, conn.rollback() on failure. This includes read-only functions.
Report rule violations by raising the exception classes in the starter file.
Dates are passed in as Python date objects. Money is returned as Decimal.
Set BORROWING_LIMIT at the top of the file to the value in your team's memo.
That clarifies it: the function expects a Python date object, but your test passes a string. Since your notes specify the input type, think about changing the value in your test call rather than adding string conversion inside the function.

ChatGPT:
You can create a date object using Python’s datetime module. After that, your existing timedelta(days=7) expression can add seven days to it.

What would your test call look like if you constructed a date for June 28, 2026 instead of passing '2026-06-28'? Make sure the date class is imported in your test file, too.

Remember to log the question and what you changed in AI_LOG.md.

Me:
So I'm trying something like this now - but I'm not sure it's working?

cd = datetime.datetime(checkout_date)
    cursor.execute(
        "INSERT INTO checkout (member_id, tool_id, staff_id, checkout_date, due_date) "
        "VALUES (%s, %s, %s, %s, %s)",
        (member_id, tool_id, staff_id, checkout_date, cd + timedelta(days=7))
    )

ChatGPT:
The part to check is datetime.datetime(checkout_date). The datetime constructor expects separate components such as a year, month, and day; it doesn’t take an existing date object as its only argument.

Your notes say checkout_date is already supposed to be a Python date object. A date object can be added directly to a timedelta, so think back to where that value comes from: did you update the argument in your test call to pass a date object instead of the string '2026-06-28'?

You can check what the function is receiving by printing type(checkout_date) before the insert. What does it show? If there’s a new error, share the traceback and we can work through it.

Remember to log what you tried and learned in AI_LOG.md.

Me:
Ok so there was an error in my tester file, but I fixed that. I'm still getting this error though?

Traceback (most recent call last):
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/julias_testers.py", line 25, in <module>
    checkoutTool = app.checkout_tool(conn, 1873, 736, 1, '2026-06-28')
  File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/library_app.py", line 184, in checkout_tool
    (member_id, tool_id, staff_id, checkout_date, checkout_date + timedelta(days=7))
                                                  ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~
TypeError: can only concatenate str (not "datetime.timedelta") to str
The traceback shows that the test call is still passing '2026-06-28' as a string. That explains why adding a timedelta still fails.

Take another look at line 25 of julias_testers.py. Your project notes say the argument should be a Python date object. What could you use in place of the quoted string to construct one?

If you believe you already changed that line, check that you saved the file and are running the same copy you edited—the traceback shows the path Python is using.

Remember to record what you tried in AI_LOG.md.

Me:
Can you explain this error to me?
File "/Users/juliaholzbach/jholzba/taylor/DatabaseManagementSystemsProject/part3/library_app.py", line 219, in return_tool
    days_late = (return_date - checkout[3]).days
                 ~~~~~~~~~~~~^~~~~~~~~~~~~
TypeError: unsupported operand type(s) for -: 'datetime.datetime' and 'datetime.date'
Python is telling you that the two values in this subtraction have different types:

return_date is a datetime.datetime, which includes a date and a time.
checkout[3] is a datetime.date, which contains just a date.
Python doesn’t support subtracting one type directly from the other. Since your project notes say dates are passed as Python date objects, look at how you’re constructing return_date in your test call. Are you creating a datetime where you intended to create a date?

You can print type(return_date) and type(checkout[3]) immediately before the subtraction to confirm. Then, after adjusting your test input, try it again and see what happens.

Remember to record the error, what you asked, and what you changed in AI_LOG.md.

