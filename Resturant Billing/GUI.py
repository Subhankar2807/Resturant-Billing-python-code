import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import pandas as pd
from database import Database, seed_menu
from reports import generate_bill_pdf


class RestaurantGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Restaurant Billing System")
        self.db = Database()
        seed_menu(self.db)

        self.order_items = []
        self.total_amount = 0.0

        self.create_widgets()

    def create_widgets(self):
        # Mode selection
        self.mode_var = tk.StringVar(value='Dine-In')
        ttk.Label(self.root, text="Select Mode:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Radiobutton(self.root, text='Dine-In', variable=self.mode_var, value='Dine-In').grid(row=0, column=1)
        ttk.Radiobutton(self.root, text='Takeaway', variable=self.mode_var, value='Takeaway').grid(row=0, column=2)

        # Menu selection
        ttk.Label(self.root, text="Menu Items:").grid(row=1, column=0, padx=5, pady=5)
        self.menu_var = tk.StringVar()
        self.menu_combo = ttk.Combobox(self.root, textvariable=self.menu_var, state='readonly')
        self.load_menu()
        self.menu_combo.grid(row=1, column=1)

        # Quantity
        ttk.Label(self.root, text="Quantity:").grid(row=1, column=2)
        self.qty_var = tk.IntVar(value=1)
        ttk.Spinbox(self.root, from_=1, to=100, textvariable=self.qty_var, width=5).grid(row=1, column=3)

        # Add button
        ttk.Button(self.root, text="Add Item", command=self.add_item).grid(row=1, column=4, padx=5)

        # Treeview for order items
        self.tree = ttk.Treeview(self.root, columns=('Item', 'Quantity', 'Unit Price', 'Total'), show='headings')
        for col in ('Item', 'Quantity', 'Unit Price', 'Total'):
            self.tree.heading(col, text=col)
        self.tree.grid(row=2, column=0, columnspan=5, padx=5, pady=5)

        # Total display
        self.total_label = ttk.Label(self.root, text="Total: 0.00")
        self.total_label.grid(row=3, column=0, padx=5, pady=5)

        # Discount
        ttk.Label(self.root, text="Discount (%):").grid(row=3, column=1)
        self.discount_var = tk.DoubleVar(value=0.0)
        ttk.Spinbox(self.root, from_=0, to=100, textvariable=self.discount_var, width=5).grid(row=3, column=2)

        # Tax
        ttk.Label(self.root, text="Tax (%):").grid(row=3, column=3)
        self.tax_var = tk.DoubleVar(value=5.0)
        ttk.Spinbox(self.root, from_=0, to=100, textvariable=self.tax_var, width=5).grid(row=3, column=4)

        # Buttons for bill, save, report
        ttk.Button(self.root, text="Generate Bill", command=self.generate_bill).grid(row=4, column=0, padx=5)
        ttk.Button(self.root, text="Save Transaction", command=self.save_transaction).grid(row=4, column=1, padx=5)
        ttk.Button(self.root, text="View Transactions", command=self.view_transactions).grid(row=4, column=2, padx=5)

    def load_menu(self):
        items = [name for name, price in self.db.get_menu_items()]
        self.menu_combo['values'] = items
        if items:
            self.menu_combo.current(0)

    def add_item(self):
        item_name = self.menu_var.get()
        qty = self.qty_var.get()
        menu_data = dict(self.db.get_menu_items())
        unit_price = menu_data.get(item_name, 0)
        total_price = unit_price * qty
        self.order_items.append((item_name, qty, unit_price, total_price))
        self.tree.insert('', 'end', values=(item_name, qty, f"{unit_price:.2f}", f"{total_price:.2f}"))
        self.update_total()

    def update_total(self):
        self.total_amount = sum(item[3] for item in self.order_items)
        self.total_label.config(text=f"Total: {self.total_amount:.2f}")

    def generate_bill(self):
        if not self.order_items:
            messagebox.showwarning("No items", "Add items to generate bill.")
            return
        discount = self.discount_var.get()
        tax = self.tax_var.get()
        subtotal = self.total_amount
        discount_amount = (discount / 100) * subtotal
        taxable_amount = subtotal - discount_amount
        tax_amount = (tax / 100) * taxable_amount
        grand_total = taxable_amount + tax_amount
        
        filename = generate_bill_pdf(
            self.order_items, self.mode_var.get(),
            subtotal, discount_amount, tax_amount, grand_total
        )
        messagebox.showinfo("Bill Generated", f"Bill saved as {filename}")

    def save_transaction(self):
        if not self.order_items:
            messagebox.showwarning("No items", "Add items before saving.")
            return
        mode = self.mode_var.get()
        discount = self.discount_var.get()
        tax = self.tax_var.get()
        subtotal = self.total_amount
        discount_amount = (discount / 100) * subtotal
        taxable_amount = subtotal - discount_amount
        tax_amount = (tax / 100) * taxable_amount
        grand_total = taxable_amount + tax_amount
        payment_method = simpledialog.askstring("Payment Method", "Enter payment method (Cash/Card):")
        if not payment_method:
            messagebox.showwarning("Input needed", "Payment method is required.")
            return
        items_str = ', '.join([f"{name} x{qty}" for name, qty, _, _ in self.order_items])
        self.db.add_transaction((
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            mode,
            items_str,
            self.total_amount,
            (tax / 100) * (self.total_amount - (discount / 100) * self.total_amount),
            (discount / 100) * self.total_amount,
            (self.total_amount - (discount / 100) * self.total_amount) + (tax / 100) * (self.total_amount - (discount / 100) * self.total_amount),
            payment_method
        ))
        messagebox.showinfo("Saved", "Transaction saved.")
        # Reset order
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.order_items.clear()
        self.update_total()

    def view_transactions(self):
        import pandas as pd
        df = self.db.get_all_transactions()
        if df.empty:
            messagebox.showinfo("No Transactions", "No transactions found.")
            return
        top = tk.Toplevel(self.root)
        top.title("Transactions")
        tree = ttk.Treeview(top, columns=list(df.columns), show='headings')
        for col in df.columns:
            tree.heading(col, text=col)
        for _, row in df.iterrows():
            tree.insert('', 'end', values=list(row))
        tree.pack(fill='both', expand=True)