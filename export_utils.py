import sqlite3
import pandas as pd

DB_NAME = "erp.db"

def export_sales_excel():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql("SELECT * FROM sales", conn)
    conn.close()
    df.to_excel("sales_report.xlsx", index=False)


def export_employees_excel():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql("SELECT * FROM employees", conn)
    conn.close()
    df.to_excel("employees_report.xlsx", index=False)

def export_warehouse_excel():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    df.to_excel("warehouse_report.xlsx",index=False)