import sqlite3

conn = sqlite3.connect("users.db")
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS users")
cur.execute("CREATE TABLE users (username TEXT, password TEXT)")

cur.execute("INSERT INTO users VALUES ('john', 'secure123')")
cur.execute("INSERT INTO users VALUES ('admin', 'supersecretadmin')")

conn.commit()
conn.close()
