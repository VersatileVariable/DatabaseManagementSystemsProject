from datetime import date

import mysql.connector

import library_app as app

DB_CONFIG = dict(host="127.0.0.1", port=3306, user="root", password="15Fairies", database="library")

conn = mysql.connector.connect(**DB_CONFIG, autocommit=False)

#Checking find_members
members = app.find_members(conn, "john")
#print(members)

member_history = app.member_history(conn, 1873)
print(member_history)