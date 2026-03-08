import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import pandas as pd
from datetime import datetime
import os

# --- Setup Reports Folder ---
if not os.path.exists("reports"):
    os.makedirs("reports")

# --- Setup Database ---
conn = sqlite3.connect("inventory.db")
c = conn.cursor()

# Tables
c.execute('''
CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    contact TEXT
)
''')
c.execute('''
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    quantity INTEGER,
    price REAL,
    supplier_id INTEGER
)
''')
c.execute('''
CREATE TABLE IF NOT EXISTS purchase_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    date TEXT
)
''')
conn.commit()

# --- Tkinter GUI ---
root = tk.Tk()
root.title("Inventory Management System")
root.geometry("1000x600")

tabControl = ttk.Notebook(root)
tab_products = ttk.Frame(tabControl)
tab_suppliers = ttk.Frame(tabControl)
tab_orders = ttk.Frame(tabControl)
tabControl.add(tab_products, text='Products')
tabControl.add(tab_suppliers, text='Suppliers')
tabControl.add(tab_orders, text='Purchase Orders')
tabControl.pack(expand=1, fill="both")

# --- Products Tab ---
tree_products = ttk.Treeview(tab_products, columns=("ID","Name","Category","Qty","Price"), show='headings')
tree_products.heading("ID", text="ID")
tree_products.heading("Name", text="Name")
tree_products.heading("Category", text="Category")
tree_products.heading("Qty", text="Quantity")
tree_products.heading("Price", text="Price")
tree_products.pack(pady=20)

product_entries = {}
labels = ["Name", "Category", "Quantity", "Price"]
for i, label in enumerate(labels):
    tk.Label(tab_products, text=label).pack()
    product_entries[label] = tk.Entry(tab_products)
    product_entries[label].pack()

def add_product():
    try:
        name = product_entries["Name"].get()
        category = product_entries["Category"].get()
        qty = int(product_entries["Quantity"].get())
        price = float(product_entries["Price"].get())
        c.execute("INSERT INTO products (name, category, quantity, price) VALUES (?,?,?,?)",
                  (name, category, qty, price))
        conn.commit()
        tree_products.insert('', tk.END, values=(c.lastrowid, name, category, qty, price))
        messagebox.showinfo("Success", f"Product {name} added!")
        for entry in product_entries.values():
            entry.delete(0, tk.END)
    except:
        messagebox.showerror("Error", "Invalid input!")

def export_products():
    c.execute("SELECT * FROM products")
    data = c.fetchall()
    df = pd.DataFrame(data, columns=["ID","Name","Category","Quantity","Price","SupplierID"])
    file_path = f"reports/products_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df.to_excel(file_path, index=False)
    messagebox.showinfo("Exported", f"Products exported to {file_path}")

tk.Button(tab_products, text="Add Product", command=add_product).pack(pady=5)
tk.Button(tab_products, text="Export Products to Excel", command=export_products).pack(pady=5)

root.mainloop()