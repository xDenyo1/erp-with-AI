import tkinter as tk
import sqlite3
from openai import OpenAI


client = OpenAI(api_key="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")
DB_NAME = "erp.db"


def get_erp_context():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*), IFNULL(SUM(total),0) FROM sales")
    orders, revenue = cursor.fetchone()

    cursor.execute("SELECT COUNT(*) FROM products WHERE quantity < 10")
    low_stock = cursor.fetchone()[0]

    conn.close()

    return f"""
ERP SUMMARY:
- Total Orders: {orders}
- Total Revenue: {revenue}
- Low Stock Items: {low_stock}
"""


def ask_ai(question):
    context = get_erp_context()

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "You are an ERP business assistant AI."},
            {"role": "user", "content": f"{context}\nUser Question: {question}"}
        ],
        temperature=0.4
    )

    return response.choices[0].message.content

def open_ai_chat():
    win = tk.Toplevel()
    win.title("AI Assistant")
    win.geometry("520x480")

    chat = tk.Text(win, state="disabled", wrap="word")
    chat.pack(expand=True, fill="both", padx=10, pady=10)

    entry = tk.Entry(win)
    entry.pack(fill="x", padx=10, pady=5)

    def send():
        user_msg = entry.get()
        if not user_msg:
            return

        entry.delete(0, "end")

        chat.config(state="normal")
        chat.insert("end", f"You: {user_msg}\n")
        chat.config(state="disabled")

        reply = ask_ai(user_msg)

        chat.config(state="normal")
        chat.insert("end", f"AI: {reply}\n\n")
        chat.config(state="disabled")
        chat.see("end")

    tk.Button(
        win,
        text="Send",
        bg="#8e44ad",
        fg="white",
        bd=0,
        command=send
    ).pack(pady=10)