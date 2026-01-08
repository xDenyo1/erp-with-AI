import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib
import subprocess
import sys

DB_NAME = "erp.db"


def login():
    username = entry_user.get()
    password = entry_pass.get()

    hashed = hashlib.sha256(password.encode()).hexdigest()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM users
        WHERE username=? AND password=?
    """, (username, hashed))

    user = cursor.fetchone()
    conn.close()

    if user:
        messagebox.showinfo("Success", "Login successful")
        root.destroy()
        subprocess.Popen([sys.executable, "main.py"])
    else:
        messagebox.showerror("Error", "Invalid username or password")


root = tk.Tk()
root.title("ERP Login")
root.geometry("400x300")
root.configure(bg="#ecf0f1")

tk.Label(
    root, text="ERP SYSTEM WITH AI",
    font=("Arial", 18, "bold"),
    bg="#ecf0f1"
).pack(pady=20)

tk.Label(root, text="Username", bg="#ecf0f1").pack()
entry_user = tk.Entry(root, width=30)
entry_user.pack(pady=5)

tk.Label(root, text="Password", bg="#ecf0f1").pack()
entry_pass = tk.Entry(root, show="*", width=30)
entry_pass.pack(pady=5)

tk.Button(
    root,
    text="Login",
    bg="#2980b9",
    fg="white",
    bd=0,
    width=20,
    pady=8,
    command=login
).pack(pady=20)

root.mainloop()
