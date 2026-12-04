from datetime import date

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
checkoutTool = app.checkout_tool(conn, 1873, 237, 1, '2026-06-28')
print(checkoutTool)

#return_tool(conn, checkout_id, return_date)
