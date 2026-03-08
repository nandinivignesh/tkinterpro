import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import os

# --- Setup Database ---
conn = sqlite3.connect("database.db")
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS tables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    status TEXT
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    price REAL
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_id INTEGER,
    date TEXT,
    total REAL,
    paid INTEGER DEFAULT 0
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    item_name TEXT,
    quantity INTEGER,
    price REAL
)
''')
conn.commit()

# --- Tkinter GUI ---
root = tk.Tk()
root.title("Restaurant POS System")
root.geometry("1000x600")

# --- Frames ---
top_frame = tk.Frame(root)
top_frame.pack(pady=10)
left_frame = tk.Frame(root)
left_frame.pack(side=tk.LEFT, padx=20)
right_frame = tk.Frame(root)
right_frame.pack(side=tk.RIGHT, padx=20)

# --- Sample tables ---
tables = ["Table 1", "Table 2", "Table 3", "Table 4"]
selected_table = tk.StringVar(value=tables[0])

tk.Label(top_frame, text="Select Table").pack(side=tk.LEFT)
table_menu = ttk.Combobox(top_frame, textvariable=selected_table, values=tables)
table_menu.pack(side=tk.LEFT)

# --- Sample menu items ---
menu_items = {"Burger":100, "Pizza":250, "Pasta":150, "Coke":40}

tree = ttk.Treeview(right_frame, columns=("Item","Qty","Price","Total"), show='headings')
tree.heading("Item", text="Item")
tree.heading("Qty", text="Qty")
tree.heading("Price", text="Price")
tree.heading("Total", text="Total")
tree.pack()

current_order = []

def add_item(item_name):
    qty = 1
    price = menu_items[item_name]
    total = price * qty
    current_order.append((item_name, qty, price, total))
    tree.insert('', tk.END, values=(item_name, qty, price, total))

def remove_item():
    selected = tree.selection()
    for item in selected:
        tree.delete(item)
        idx = tree.index(item)
        current_order.pop(idx)

def generate_bill():
    if not current_order:
        messagebox.showwarning("Warning", "No items in order!")
        return
    total = sum(item[3] for item in current_order)
    table = selected_table.get()
    date = datetime.now().strftime("%Y-%m-%d %H:%M")
    # Save order to DB
    c.execute("INSERT INTO orders (table_id, date, total) VALUES (?,?,?)",(tables.index(table)+1, date, total))
    order_id = c.lastrowid
    for item in current_order:
        c.execute("INSERT INTO order_items (order_id, item_name, quantity, price) VALUES (?,?,?,?)",
                  (order_id, item[0], item[1], item[2]))
    conn.commit()
    messagebox.showinfo("Bill", f"Order Total: ₹{total}")
    tree.delete(*tree.get_children())
    current_order.clear()

# --- Menu buttons ---
for item in menu_items:
    tk.Button(left_frame, text=f"{item} - ₹{menu_items[item]}", width=20, command=lambda i=item: add_item(i)).pack(pady=5)

tk.Button(right_frame, text="Remove Item", command=remove_item).pack(pady=5)
tk.Button(right_frame, text="Generate Bill", command=generate_bill).pack(pady=5)

root.mainloop()