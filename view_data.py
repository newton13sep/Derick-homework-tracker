import sqlite3

connection = sqlite3.connect("homework.db")
cursor = connection.cursor()

cursor.execute("SELECT * FROM assignments")
rows = cursor.fetchall()

for row in rows:
    print(row)

connection.close()