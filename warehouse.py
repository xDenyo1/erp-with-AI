import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from ui_utils import create_topbar
from export_utils import export_warehouse_excel

DB_NAME = "erp.db"


def show_warehouse(parent, clear_main):
    clear_main()

    frame = tk.Frame(parent, bg="#eaf4f8")
    frame.pack(expand=True, fill="both")

    # ==================================================
    # FUNCTIONS (ÖNCE!)
    # ==================================================
    def load_products():
        table.delete(*table.get_children())

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, category, quantity, price
            FROM products
        """)
        for row in cursor.fetchall():
            table.insert("", "end", values=row)
        conn.close()
    def get_selected_product():
        selected = table.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a product")
            return None

        values = table.item(selected, "values")
        return {
            "name": values[0],
            "category": values[1],
            "quantity": values[2],
            "price": values[3]
        }
    def delete_product():
        product = get_selected_product()
        if not product:
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete product: {product['name']}?"
        )

        if not confirm:
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM products WHERE name = ?",
            (product["name"],)
        )
        conn.commit()
        conn.close()

        load_products()
    def edit_product_popup():
        product = get_selected_product()
        if not product:
            return

        win = tk.Toplevel()
        win.title("Edit Product")
        win.geometry("350x380")

        fields = ["Name", "Category", "Quantity", "Price"]
        entries = {}

        for f in fields:
            tk.Label(win, text=f).pack(pady=5)
            e = tk.Entry(win)
            e.pack()
            entries[f] = e

        # Mevcut değerleri doldur
        entries["Name"].insert(0, product["name"])
        entries["Category"].insert(0, product["category"])
        entries["Quantity"].insert(0, product["quantity"])
        entries["Price"].insert(0, product["price"])

        def update_product():
            try:
                new_name = entries["Name"].get()
                category = entries["Category"].get()
                qty = int(entries["Quantity"].get())
                price = float(entries["Price"].get())
            except:
                messagebox.showerror("Error", "Invalid input")
                return

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE products
                SET name=?, category=?, quantity=?, price=?
                WHERE name=?
            """, (new_name, category, qty, price, product["name"]))

            conn.commit()
            conn.close()

            load_products()
            win.destroy()

        tk.Button(
            win,
            text="Update Product",
            bg="#f39c12",
            fg="white",
            bd=0,
            padx=15,
            pady=5,
            command=update_product
        ).pack(pady=20)


    def search_products(keyword):
        table.delete(*table.get_children())

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, category, quantity, price
            FROM products
            WHERE name LIKE ? OR category LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%"))

        for row in cursor.fetchall():
            table.insert("", "end", values=row)
        conn.close()

    def add_product_popup():
        win = tk.Toplevel()
        win.title("Add Product")
        win.geometry("350x380")

        fields = ["Name", "Category", "Quantity", "Price"]
        entries = {}

        for f in fields:
            tk.Label(win, text=f).pack(pady=5)
            e = tk.Entry(win)
            e.pack()
            entries[f] = e

        def save_product():
            try:
                name = entries["Name"].get()
                category = entries["Category"].get()
                qty = int(entries["Quantity"].get())
                price = float(entries["Price"].get())
            except:
                messagebox.showerror("Error", "Invalid input")
                return

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO products (name, category, quantity, price)
                VALUES (?, ?, ?, ?)
            """, (name, category, qty, price))

            conn.commit()
            conn.close()

            load_products()
            win.destroy()

        tk.Button(
            win,
            text="Save Product",
            bg="#2980b9",
            fg="white",
            bd=0,
            padx=15,
            pady=5,
            command=save_product
        ).pack(pady=20)

    # ==================================================
    # TOP BAR 
    # ==================================================
    topbar = create_topbar(
        frame,
        "Warehouse",
        [
            ("Export Excel", "#16a085", export_warehouse_excel),
            ("+ Add Product", "#2980b9", add_product_popup),
            ("Edit Product", "#f39c12", edit_product_popup),
            ("Delete Product", "#c0392b", delete_product)
        ]
    )

    # SEARCH
    search_var = tk.StringVar()
    tk.Entry(
        topbar,
        textvariable=search_var,
        width=30,
        font=("Arial", 11)
    ).pack(side="left", padx=10)

    tk.Button(
        topbar,
        text="Search",
        bg="#34495e",
        fg="white",
        bd=0,
        command=lambda: search_products(search_var.get())
    ).pack(side="left")

    # ==================================================
    # CONTENT
    # ==================================================
    content = tk.Frame(frame, bg="#eaf4f8")
    content.pack(expand=True, fill="both", padx=20, pady=20)

    table_frame = tk.Frame(content, bg="white")
    table_frame.pack(expand=True, fill="both")

    columns = ("Name", "Category", "Quantity", "Price")
    table = ttk.Treeview(table_frame, columns=columns, show="headings")

    for col in columns:
        table.heading(col, text=col)
        table.column(col, anchor="center")

    table.pack(expand=True, fill="both", padx=10, pady=10)

    load_products()
