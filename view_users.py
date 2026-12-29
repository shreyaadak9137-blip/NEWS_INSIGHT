
import sqlite3

conn = sqlite3.connect("news_insight.db")
cursor = conn.cursor()

cursor.execute(
    "SELECT id, name, email FROM users"
)

users = cursor.fetchall()

print("\nREGISTERED USERS")
print("----------------------------")

for user in users:
    print("ID:", user[0])
    print("Name:", user[1])
    print("Email:", user[2])
    print("----------------------------")

conn.close()
