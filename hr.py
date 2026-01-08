import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from ui_utils import create_topbar
from export_utils import export_employees_excel

DB_NAME = "erp.db"


# ==================================================
# DATABASE SETUP
# ==================================================
conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_code TEXT,
    full_name TEXT,
    department TEXT,
    position TEXT,
    status TEXT
)
""")

conn.commit()
conn.close()


# ==================================================
# MAIN HR PAGE
# ==================================================
def show_hr(parent, clear_main):
    clear_main()

    frame = tk.Frame(parent, bg="#eaf4f8")
    frame.pack(expand=True, fill="both")

    # ==================================================
    # CONTENT + TABLE (ÖNCE OLUŞUR)
    # ==================================================
    

    # ==================================================
    # FUNCTIONS (TOPBAR'DAN ÖNCE!)
    # ==================================================
    def load_employees():
        table.delete(*table.get_children())
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT emp_code, full_name, department, position, status
            FROM employees
        """)
        for row in cursor.fetchall():
            table.insert("", "end", values=row)
        conn.close()

    def get_selected_employee():
        selected = table.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select an employee")
            return None
        return table.item(selected, "values")

    def add_employee_popup():
        win = tk.Toplevel()
        win.title("Add Employee")
        win.geometry("350x420")

        fields = ["Employee Code", "Full Name", "Department", "Position", "Status"]
        entries = {}

        for f in fields:
            tk.Label(win, text=f).pack(pady=5)
            e = tk.Entry(win)
            e.pack()
            entries[f] = e

        def save_employee():
            values = [entries[f].get() for f in fields]
            if any(v.strip() == "" for v in values):
                messagebox.showerror("Error", "All fields are required")
                return

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO employees
                (emp_code, full_name, department, position, status)
                VALUES (?, ?, ?, ?, ?)
            """, values)
            conn.commit()
            conn.close()

            load_employees()
            win.destroy()

        tk.Button(win, text="Save Employee", bg="#8e44ad",
                  fg="white", command=save_employee).pack(pady=20)

    def edit_employee_popup():
        emp = get_selected_employee()
        if not emp:
            return

        win = tk.Toplevel()
        win.title("Edit Employee")
        win.geometry("350x420")

        fields = ["Employee Code", "Full Name", "Department", "Position", "Status"]
        entries = {}

        for i, f in enumerate(fields):
            tk.Label(win, text=f).pack(pady=5)
            e = tk.Entry(win)
            e.insert(0, emp[i])
            e.pack()
            entries[f] = e

        def update_employee():
            values = [entries[f].get() for f in fields]
            if any(v.strip() == "" for v in values):
                messagebox.showerror("Error", "All fields are required")
                return

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE employees
                SET emp_code=?, full_name=?, department=?, position=?, status=?
                WHERE emp_code=?
            """, (*values, emp[0]))
            conn.commit()
            conn.close()

            load_employees()
            win.destroy()

        tk.Button(win, text="Update Employee", bg="#f39c12",
                  fg="white", command=update_employee).pack(pady=20)

    def delete_employee():
        emp = get_selected_employee()
        if not emp:
            return

        if not messagebox.askyesno("Confirm Delete", f"Delete {emp[1]}?"):
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM employees WHERE emp_code=?", (emp[0],))
        conn.commit()
        conn.close()

        load_employees()

    # ==================================================
    # TOPBAR (EN SON – ARTIK HATA YOK)
    # ==================================================
    topbar = create_topbar(
        frame,
        "Human Resources",
        [
            ("Export Excel", "#16a085", export_employees_excel),
            ("Edit Employee", "#f39c12", edit_employee_popup),
            ("Delete Employee", "#c0392b", delete_employee),
            ("+ Add Employee", "#8e44ad", add_employee_popup)
        ]
    )

    tk.Entry(topbar, width=35, font=("Arial", 11)).pack(side="top", padx=10)

    content = tk.Frame(frame, bg="#eaf4f8")
    content.pack(expand=True, fill="both", padx=10, pady=10)

    table_frame = tk.Frame(content, bg="white")
    table_frame.pack(expand=True, fill="both")

    columns = ("Employee Code", "Full Name", "Department", "Position", "Status")

    table = ttk.Treeview(table_frame, columns=columns, show="headings")
    for col in columns:
        table.heading(col, text=col)
        table.column(col, anchor="center")

    table.pack(expand=True, fill="both", padx=5, pady=5)
    
    load_employees()
