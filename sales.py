import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ui_utils import create_topbar
from export_utils import export_sales_excel

DB_NAME = "erp.db"


def show_sales(parent, clear_main):
    clear_main()

    # ==================================================
    # MAIN FRAME
    # ==================================================
    frame = tk.Frame(parent, bg="#eaf4f8")
    frame.pack(expand=True, fill="both")

    # ==================================================
    # TOP BAR (BUTONLAR SONRADAN BAĞLANACAK)
    # ==================================================
    topbar = create_topbar(
        frame,
        "Sales",
        [
            ("Export Excel", "#16a085", export_sales_excel),
            ("Edit Sale", "#f39c12", lambda: edit_sale_popup()),
            ("Delete Sale", "#c0392b", lambda: delete_sale()),
            ("+ Add Sale", "#27ae60", lambda: add_sale_popup())
        ]
    )

    # SEARCH
    search_var = tk.StringVar()
    tk.Entry(topbar, textvariable=search_var, width=30,
             font=("Arial", 11)).pack(side="left", padx=10)

    tk.Button(
        topbar,
        text="Search",
        bg="#34495e",
        fg="white",
        bd=0,
        command=lambda: search_sales(search_var.get())
    ).pack(side="left")

    # ==================================================
    # CONTENT
    # ==================================================
    content = tk.Frame(frame, bg="#eaf4f8")
    content.pack(expand=True, fill="both", padx=20, pady=20)

    # ==================================================
    # TABLE
    # ==================================================
    table_frame = tk.Frame(content, bg="white")
    table_frame.pack(expand=True, fill="both")

    columns = ("Product", "Customer", "Qty", "Unit Price", "Total", "Date")
    table = ttk.Treeview(table_frame, columns=columns, show="headings")

    for col in columns:
        table.heading(col, text=col)
        table.column(col, anchor="center")

    table.pack(expand=True, fill="both", padx=10, pady=10)

    # ==================================================
    # CHART
    # ==================================================
    chart_frame = tk.Frame(content, bg="white", height=250)
    chart_frame.pack(fill="x", pady=15)

    # ==================================================
    # FUNCTIONS (TABLE VE CHART OLUŞTUKTAN SONRA!)
    # ==================================================
    def load_sales():
        if not table.winfo_exists():
            return

        table.delete(*table.get_children())

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT product, customer, quantity, unit_price, total, date
            FROM sales
        """)
        for row in cursor.fetchall():
            table.insert("", "end", values=row)
        conn.close()

    def load_chart():
        if not chart_frame.winfo_exists():
            return

        for w in chart_frame.winfo_children():
            w.destroy()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT substr(date,4,2), SUM(total)
            FROM sales
            GROUP BY substr(date,4,2)
            ORDER BY substr(date,4,2)
        """)
        data = cursor.fetchall()
        conn.close()

        if not data:
            return

        months = [m for m, _ in data]
        totals = [t for _, t in data]

        fig, ax = plt.subplots(figsize=(6, 3))
        ax.plot(months, totals, marker="o")
        ax.set_title("Monthly Sales")
        ax.set_xlabel("Month")
        ax.set_ylabel("Total Sales")

        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def get_selected_sale():
        selected = table.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a sale")
            return None
        return table.item(selected, "values")

    def add_sale_popup():
        win = tk.Toplevel()
        win.title("Add Sale")
        win.geometry("350x420")

        fields = ["Product", "Customer", "Quantity", "Unit Price", "Date"]
        entries = {}

        for f in fields:
            tk.Label(win, text=f).pack(pady=5)
            e = tk.Entry(win)
            e.pack()
            entries[f] = e

        def save_sale():
            try:
                product = entries["Product"].get()
                customer = entries["Customer"].get()
                qty = int(entries["Quantity"].get())
                price = float(entries["Unit Price"].get())
                date = entries["Date"].get()
                total = qty * price
            except:
                messagebox.showerror("Error", "Invalid input")
                return

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("SELECT quantity FROM products WHERE name=?", (product,))
            stock = cursor.fetchone()
            if not stock or stock[0] < qty:
                messagebox.showerror("Stock Error", "Insufficient stock")
                conn.close()
                return

            cursor.execute("""
                INSERT INTO sales
                (product, customer, quantity, unit_price, total, date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (product, customer, qty, price, total, date))

            cursor.execute("""
                UPDATE products
                SET quantity = quantity - ?
                WHERE name = ?
            """, (qty, product))

            conn.commit()
            conn.close()

            load_sales()
            load_chart()
            win.destroy()

        tk.Button(
            win,
            text="Save Sale",
            bg="#27ae60",
            fg="white",
            bd=0,
            command=save_sale
        ).pack(pady=20)

    def delete_sale():
        sale = get_selected_sale()
        if not sale:
            return

        if not messagebox.askyesno("Confirm", "Delete selected sale?"):
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM sales
            WHERE product=? AND customer=? AND date=?
        """, (sale[0], sale[1], sale[5]))

        conn.commit()
        conn.close()

        load_sales()
        load_chart()

    def edit_sale_popup():
        sale = get_selected_sale()
        if not sale:
            return

        win = tk.Toplevel()
        win.title("Edit Sale")
        win.geometry("350x420")

        fields = ["Product", "Customer", "Quantity", "Unit Price", "Date"]
        entries = {}

        for i, f in enumerate(fields):
            tk.Label(win, text=f).pack(pady=5)
            e = tk.Entry(win)
            e.insert(0, sale[i])
            e.pack()
            entries[f] = e

        def update_sale():
            try:
                product = entries["Product"].get()
                customer = entries["Customer"].get()
                qty = int(entries["Quantity"].get())
                price = float(entries["Unit Price"].get())
                date = entries["Date"].get()
                total = qty * price
            except:
                messagebox.showerror("Error", "Invalid input")
                return

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE sales
                SET product=?, customer=?, quantity=?, unit_price=?, total=?, date=?
                WHERE product=? AND customer=? AND date=?
            """, (
                product, customer, qty, price, total, date,
                sale[0], sale[1], sale[5]
            ))

            conn.commit()
            conn.close()

            load_sales()
            load_chart()
            win.destroy()

        tk.Button(
            win,
            text="Update Sale",
            bg="#f39c12",
            fg="white",
            command=update_sale
        ).pack(pady=20)

    def search_sales(keyword):
        if not table.winfo_exists():
            return

        table.delete(*table.get_children())

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT product, customer, quantity, unit_price, total, date
            FROM sales
            WHERE product LIKE ? OR customer LIKE ? OR date LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))

        for row in cursor.fetchall():
            table.insert("", "end", values=row)
        conn.close()

    # ==================================================
    # INITIAL LOAD
    # ==================================================
    load_sales()
    load_chart()
