import sqlite3

conn = sqlite3.connect("erp.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    code TEXT,
    quantity INTEGER,
    supply_date TEXT,
    location TEXT
)
""")

conn.commit()
conn.close()
