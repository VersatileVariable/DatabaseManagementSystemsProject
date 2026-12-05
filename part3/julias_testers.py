
import datetime


import mysql.connector


import library_app as app


#DB_CONFIG = dict(host="127.0.0.1", port=3306, user="root", password="15Fairies", database="library")
DB_CONFIG = dict(host="127.0.0.1", port=3306, user="root", password="mysql", database="library_test_proj3")


conn = mysql.connector.connect(**DB_CONFIG, autocommit=False)


#Checking find_members
members = app.find_members(conn, "john")
#print(members)


member_history = app.member_history(conn, 1873)
#print(member_history)


member_id = 1,873
#tested_values =
# 237
# 736
# 1000
#466
#400
dte = datetime.datetime(2026, 6, 28)
#checkoutTool = app.checkout_tool(conn, 1873, 400, 1, dte)
#print(checkoutTool)

rd = datetime.datetime(2026, 7, 28)
app.return_tool(conn, 23777, rd)
