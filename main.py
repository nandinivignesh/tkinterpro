import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
import os

# --- Create Reports Folder if not exists ---
if not os.path.exists("reports"):
    os.makedirs("reports")

# --- Database Setup ---
conn = sqlite3.connect('billing.db')
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    customer_name TEXT,
    total REAL,
    gst_total REAL,
    grand_total REAL
)
''')
conn.commit()

# --- Tkinter Setup ---
root = tk.Tk()
root.title("Billing & Invoice System")
root.geometry("900x600")

# --- Product Entry Frame ---
frame = tk.Frame(root)
frame.pack(pady=20)

tk.Label(frame, text="Product Name").grid(row=0, column=0)
tk.Label(frame, text="Quantity").grid(row=0, column=1)
tk.Label(frame, text="Price").grid(row=0, column=2)
tk.Label(frame, text="GST %").grid(row=0, column=3)

name_entry = tk.Entry(frame)
qty_entry = tk.Entry(frame)
price_entry = tk.Entry(frame)
gst_entry = tk.Entry(frame)

name_entry.grid(row=1, column=0)
qty_entry.grid(row=1, column=1)
price_entry.grid(row=1, column=2)
gst_entry.grid(row=1, column=3)

# --- Treeview for Cart ---
tree = ttk.Treeview(root, columns=("Name","Qty","Price","GST","Total"), show='headings')
tree.heading("Name", text="Product Name")
tree.heading("Qty", text="Quantity")
tree.heading("Price", text="Price")
tree.heading("GST", text="GST %")
tree.heading("Total", text="Total")
tree.pack(pady=20)

invoice_items = []

# --- Functions ---
def add_item():
    try:
        name = name_entry.get()
        qty = int(qty_entry.get())
        price = float(price_entry.get())
        gst = float(gst_entry.get())
        total = price*qty + (price*qty*gst/100)
        invoice_items.append((name, qty, price, gst, total))
        tree.insert('', tk.END, values=(name, qty, price, gst, total))
        name_entry.delete(0, tk.END)
        qty_entry.delete(0, tk.END)
        price_entry.delete(0, tk.END)
        gst_entry.delete(0, tk.END)
    except ValueError:
        messagebox.showerror("Error", "Enter valid data!")

def generate_invoice():
    if not invoice_items:
        messagebox.showwarning("Warning", "No items added!")
        return

    customer = "Customer"
    date = datetime.now().strftime("%Y-%m-%d %H:%M")
    total = sum(item[4] for item in invoice_items)
    gst_total = sum(item[2]*item[1]*item[3]/100 for item in invoice_items)
    grand_total = total

    # --- Save invoice in database ---
    c.execute("INSERT INTO invoices (date, customer_name, total, gst_total, grand_total) VALUES (?,?,?,?,?)",
              (date, customer, total, gst_total, grand_total))
    invoice_id = c.lastrowid
    conn.commit()

    # --- Generate PDF ---
    pdf_file = f"reports/Invoice_{invoice_id}.pdf"
    pdf = canvas.Canvas(pdf_file, pagesize=A4)
    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 800, f"Invoice ID: {invoice_id}")
    pdf.drawString(50, 780, f"Date: {date}")
    pdf.drawString(50, 760, f"Customer: {customer}")
    y = 740
    pdf.drawString(50, y, "Product | Qty | Price | GST% | Total")
    y -= 20
    for item in invoice_items:
        pdf.drawString(50, y, f"{item[0]} | {item[1]} | {item[2]} | {item[3]} | {item[4]:.2f}")
        y -= 20
    y -= 10
    pdf.drawString(50, y, f"Total: {total:.2f}")
    pdf.drawString(50, y-20, f"GST Total: {gst_total:.2f}")
    pdf.drawString(50, y-40, f"Grand Total: {grand_total:.2f}")
    pdf.save()

    messagebox.showinfo("Success", f"Invoice saved as {pdf_file}")

    # --- Clear cart ---
    tree.delete(*tree.get_children())
    invoice_items.clear()

# --- Buttons ---
tk.Button(root, text="Add Item", command=add_item).pack(pady=5)
tk.Button(root, text="Generate Invoice", command=generate_invoice).pack(pady=5)

root.mainloop()