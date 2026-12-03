from datetime import date

import mysql.connector

import library_app as app

<<<<<<< HEAD:julias_testers.py
DB_CONFIG = dict(host="127.0.0.1", port=3306, user="root", password="15Fairies", database="library")
=======
DB_CONFIG = dict(host="127.0.0.1", port=3306, user="root", password="mysql", database="library_test_proj3")
>>>>>>> 058f13be5120ddfd231c029174e469282bdb3906:part3/julias_testers.py

conn = mysql.connector.connect(**DB_CONFIG, autocommit=False)

#Checking find_members
members = app.find_members(conn, "john")
print(members)

member_history = app.member_history(conn, 1873)
#print(member_history)

member_id = 1,873
#tested_values = 237, 736, 1000
#checkoutTool = app.checkout_tool(conn, 1873, 736, 1, '2026-06-28')
#print(checkoutTool)