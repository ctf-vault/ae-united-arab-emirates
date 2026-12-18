import sqlite3

conn = sqlite3.connect("users.db")
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS users;")
cur.execute("CREATE TABLE users (username TEXT, password TEXT);")

# Add an admin user that players need to bypass via SQL injection
cur.execute("INSERT INTO users VALUES (?, ?)", ("admin", "randomly_generated_secure_password_12345"))

conn.commit()
conn.close()
print("[+] User DB initialized.")
