import sqlite3
import hashlib

DB_NAME = "erp.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

# DEFAULT ADMIN
password = hashlib.sha256("admin123".encode()).hexdigest()

cursor.execute("""
INSERT OR IGNORE INTO users (username, password, role)
VALUES (?, ?, ?)
""", ("admin", password, "Admin"))

conn.commit()
conn.close()

print("Admin user created -> admin / admin123")
