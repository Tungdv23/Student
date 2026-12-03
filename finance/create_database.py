import sqlite3
#connect database
conn = sqlite3.connect("database/finance.db")

#thuc thi sql
with open("database/init.sql", "r", encoding="utf-8") as file:
    conn.executescript(file.read())
conn.commit()
conn.close()

print("database thanh cong")

#python create_database.py