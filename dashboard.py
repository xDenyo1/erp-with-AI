import tkinter as tk
from tkinter import ttk
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ui_utils import create_topbar, create_card

DB_NAME = "erp.db"


def show_dashboard(parent, clear_main):
    clear_main()

    frame = tk.Frame(parent, bg="#eaf4f8")
    frame.pack(expand=True, fill="both")

    # ==================================================
    # DATABASE QUERIES
    # ==================================================
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT IFNULL(SUM(total),0) FROM sales")
    total_sales = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM sales")
    total_orders = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM products WHERE quantity < 10")
    low_stock = cursor.fetchone()[0]

    cursor.execute("""
        SELECT substr(date, 4, 2), SUM(total)
        FROM sales
        GROUP BY substr(date, 4, 2)
        ORDER BY substr(date, 4, 2)
    """)
    sales_data = cursor.fetchall()

    conn.close()

    # ==================================================
    # TOP BAR
    # ==================================================
    topbar = create_topbar(frame, "Dashboard")

    # ===== GLOBAL SEARCH =====
    search_var = tk.StringVar()

    tk.Entry(
        topbar,
        textvariable=search_var,
        width=35,
        font=("Arial", 11)
    ).pack(side="left", padx=10)

    tk.Button(
        topbar,
        text="Global Search",
        bg="#8e44ad",
        fg="white",
        bd=0,
        padx=12,
        pady=5,
        command=lambda: global_search(search_var.get())
    ).pack(side="left")

    # ==================================================
    # KPI CARDS
    # ==================================================
    cards = tk.Frame(frame, bg="#eaf4f8")
    cards.pack(fill="x", padx=20, pady=15)

    create_card(cards, "Total Sales", f"₺ {total_sales:.2f}", bg="white")
    create_card(cards, "Total Orders", total_orders, bg="white")
    create_card(cards, "Total Products", total_products, bg="white")
    create_card(cards, "Low Stock Items", low_stock, bg="white")

    # ==================================================
    # CHART AREA
    # ==================================================
    chart_frame = tk.Frame(frame, bg="white")
    chart_frame.pack(fill="both", expand=True, padx=20, pady=20)

    if sales_data:
        months = [row[0] for row in sales_data]
        totals = [row[1] for row in sales_data]

        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(months, totals, marker="o")
        ax.set_title("Monthly Sales Overview")
        ax.set_xlabel("Month")
        ax.set_ylabel("Total Sales")

        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
    else:
        tk.Label(
            chart_frame,
            text="No sales data available",
            bg="white",
            fg="gray",
            font=("Arial", 12)
        ).pack(expand=True)


# ==================================================
# GLOBAL SEARCH FUNCTION
# ==================================================
def global_search(keyword):
    win = tk.Toplevel()
    win.title("Global Search Results")
    win.geometry("700x400")

    table = ttk.Treeview(
        win,
        columns=("Module", "Details"),
        show="headings"
    )
    table.heading("Module", text="Module")
    table.heading("Details", text="Details")
    table.pack(expand=True, fill="both", padx=10, pady=10)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # SEARCH SALES
    cursor.execute("""
        SELECT product, customer, date
        FROM sales
        WHERE product LIKE ? OR customer LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%"))

    for row in cursor.fetchall():
        table.insert(
            "", "end",
            values=("Sales", f"{row[0]} | {row[1]} | {row[2]}")
        )

    # SEARCH WAREHOUSE
    cursor.execute("""
        SELECT name, category
        FROM products
        WHERE name LIKE ? OR category LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%"))

    for row in cursor.fetchall():
        table.insert(
            "", "end",
            values=("Warehouse", f"{row[0]} | {row[1]}")
        )

    conn.close()
