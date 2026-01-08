import tkinter as tk
from tkinter import ttk
from datetime import datetime
def create_topbar(parent, title, buttons=None, username="Ahmet Yılmaz"):
    topbar = tk.Frame(parent, bg="white", height=60)
    topbar.pack(fill="x",side="top")

    # ===== LEFT TITLE =====
    tk.Label(
        topbar,
        text=title,
        bg="white",
        font=("Arial", 14, "bold")
    ).pack(side="left", padx=20)

    # ===== RIGHT USER INFO =====
    user_frame = tk.Frame(topbar, bg="white")
    user_frame.pack(side="right", padx=20)

    name_label = tk.Label(
        user_frame,
        text=f"👤 {username}",
        bg="white",
        font=("Arial", 10, "bold")
    )
    name_label.pack(anchor="e")

    time_label = tk.Label(
        user_frame,
        bg="white",
        font=("Arial", 9),
        fg="gray"
    )
    time_label.pack(anchor="e")

    def update_time():
        now = datetime.now().strftime("%d.%m.%Y  %H:%M:%S")
        time_label.config(text=f"🕒 {now}")
        time_label.after(1000, update_time)

    update_time()

    # ===== ACTION BUTTONS =====
    if buttons:
        for text, color, command in reversed(buttons):
            tk.Button(
                topbar,
                text=text,
                bg=color,
                fg="white",
                bd=0,
                padx=15,
                pady=5,
                command=command
            ).pack(side="right", padx=10)

    return topbar



def create_card(parent, title, value, bg="#ffffff"):
    card = tk.Frame(parent, bg=bg, height=90)
    card.pack(side="left", expand=True, fill="both", padx=10)

    tk.Label(card, text=title, bg=bg, fg="gray").pack(anchor="w", padx=15, pady=5)
    tk.Label(card, text=value, bg=bg, font=("Arial", 18, "bold")).pack(anchor="w", padx=15)
