import tkinter as tk
from tkinter import ttk
from ai_chatbot import open_ai_chat

# ===== PAGE IMPORTS =====
from sales import show_sales
from warehouse import show_warehouse
from hr import show_hr
from dashboard import show_dashboard

# Eğer dashboard dosyan varsa:
# from dashboard import show_dashboard


# ===== ROOT =====
root = tk.Tk()
root.title("ERP System With AI")
root.geometry("1200x700")
root.configure(bg="#ecf0f1")


# ===== TREEVIEW STYLE (GLOBAL) =====
style = ttk.Style()
style.theme_use("default")

style.configure(
    "Treeview",
    background="white",
    foreground="black",
    rowheight=28,
    fieldbackground="white"
)

style.map(
    "Treeview",
    background=[("selected", "#3498db")]
)


# ===== MAIN LAYOUT =====
container = tk.Frame(root)
container.pack(expand=True, fill="both")

# ===== SIDEBAR =====
sidebar = tk.Frame(container, bg="#2c3e50", width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

# ===== MAIN AREA =====
main_area = tk.Frame(container, bg="#ecf0f1")
main_area.pack(side="right", expand=True, fill="both")


# ===== CLEAR MAIN AREA =====
def clear_main():
    for widget in main_area.winfo_children():
        widget.destroy()
import tkinter as tk
from ai_chatbot import ask_ai

# ai chat bot#
def open_ai_chat():
    win = tk.Toplevel()
    win.title("AI Assistant")
    win.geometry("520x480")

    chat = tk.Text(win, state="disabled", wrap="word")
    chat.pack(expand=True, fill="both", padx=10, pady=10)

    entry = tk.Entry(win)
    entry.pack(fill="x", padx=10)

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
        bg="#9b59b6",
        fg="white",
        command=send
    ).pack(pady=10)


# ===== SIDEBAR BUTTON =====
def sidebar_button(text, command):
    btn = tk.Button(
        sidebar,
        text=text,
        font=("Arial", 11),
        fg="white",
        bg="#2c3e50",
        activebackground="#34495e",
        activeforeground="white",
        bd=0,
        padx=20,
        pady=12,
        anchor="w",
        command=command
    )
    btn.pack(fill="x")
    return btn


# ===== ACTIVE PAGE HIGHLIGHT =====
def set_active(btn):
    for child in sidebar.winfo_children():
        if isinstance(child, tk.Button):
            child.configure(bg="#2c3e50")
    btn.configure(bg="#34495e")


# ===== SIDEBAR HEADER =====
tk.Label(
    sidebar,
    text="ERP SYSTEM",
    bg="#2c3e50",
    fg="white",
    font=("Arial", 14, "bold")
).pack(pady=20)


# ===== SIDEBAR BUTTONS =====

# Eğer dashboard sayfan yoksa bunu şimdilik pas geçebilirsin
btn_dashboard = sidebar_button(
    "Dashboard",
    lambda: [set_active(btn_dashboard), show_dashboard(main_area, clear_main)]
)

btn_warehouse = sidebar_button(
    "Warehouse",
    lambda: [set_active(btn_warehouse), show_warehouse(main_area, clear_main)]
)

btn_sales = sidebar_button(
    "Sales",
    lambda: [set_active(btn_sales), show_sales(main_area, clear_main)]
)

btn_hr = sidebar_button(
    "Human Resources",
    lambda: [set_active(btn_hr), show_hr(main_area, clear_main)]
)
btn_ai = tk.Button(
    sidebar,
    text="🤖 AI Assistant",
    font=("Arial", 11, "bold"),
    bg="#8e44ad",
    fg="white",
    bd=0,
    pady=12,
    command=open_ai_chat
)
btn_ai.pack(fill="x", padx=10, pady=5)
    

# ===== DEFAULT PAGE =====
set_active(btn_dashboard)   
show_dashboard(main_area, clear_main)


root.mainloop()
