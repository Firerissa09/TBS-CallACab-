#payment_system.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from utils import format_currency


class PaymentSystem:
    def __init__(self, parent, booking_id, amount, customer_id):
        self.parent = parent
        self.booking_id = booking_id
        self.amount = amount
        self.customer_id = customer_id
        self.db = Database()

    def show_payment_window(self):

        self.payment_window = tk.Toplevel(self.parent)
        self.payment_window.title(f"Payment - Booking #{self.booking_id}")
        self.payment_window.geometry("500x600")
        self.payment_window.resizable(False, False)


        tk.Label(self.payment_window,
                 text="💳 PAYMENT",
                 font=("Arial", 16, "bold"),
                 fg="#2c3e50").pack(pady=20)


        tk.Label(self.payment_window,
                 text=f"Total Amount:",
                 font=("Arial", 12)).pack()

        tk.Label(self.payment_window,
                 text=format_currency(self.amount),
                 font=("Arial", 24, "bold"),
                 fg="#27ae60").pack(pady=10)


        method_frame = ttk.LabelFrame(self.payment_window,
                                      text="Select Payment Method",
                                      padding=20)
        method_frame.pack(fill="x", padx=30, pady=20)

        self.payment_method = tk.StringVar(value="Cash")

        methods = [
            ("💵 Cash", "Cash"),
            ("💳 Credit Card", "Credit Card"),
            ("🏦 Debit Card", "Debit Card"),
            ("🔵 MobilePay", "MobilePay")
        ]

        for text, value in methods:
            ttk.Radiobutton(method_frame,
                            text=text,
                            variable=self.payment_method,
                            value=value,
                            font=("Arial", 11)).pack(anchor="w", pady=8)


        self.card_frame = ttk.LabelFrame(self.payment_window,
                                         text="Card Details",
                                         padding=15)


        tk.Label(self.card_frame, text="Card Number:").grid(row=0, column=0, sticky="w", pady=5)
        self.card_number = ttk.Entry(self.card_frame, width=30)
        self.card_number.grid(row=0, column=1, pady=5, padx=(10, 0))


        tk.Label(self.card_frame, text="Expiry Date (MM/YY):").grid(row=1, column=0, sticky="w", pady=5)
        self.expiry_date = ttk.Entry(self.card_frame, width=15)
        self.expiry_date.grid(row=1, column=1, sticky="w", pady=5, padx=(10, 0))


        tk.Label(self.card_frame, text="CVV:").grid(row=2, column=0, sticky="w", pady=5)
        self.cvv = ttk.Entry(self.card_frame, width=10, show="*")
        self.cvv.grid(row=2, column=1, sticky="w", pady=5, padx=(10, 0))


        self.payment_method.trace('w', self.toggle_card_details)


        ttk.Button(self.payment_window,
                   text="PAY NOW",
                   command=self.process_payment,
                   style="Accent.TButton").pack(pady=30)


        style = ttk.Style()
        style.configure("Accent.TButton",
                        background="#27ae60",
                        foreground="white",
                        font=("Arial", 12, "bold"))

        self.payment_window.mainloop()

    def toggle_card_details(self, *args):

        if self.payment_method.get() in ["Credit Card", "Debit Card"]:
            self.card_frame.pack(fill="x", padx=30, pady=10, before=self.payment_window.winfo_children()[-1])
        else:
            self.card_frame.pack_forget()

    def validate_card_details(self):

        if self.payment_method.get() not in ["Credit Card", "Debit Card"]:
            return True

        card_num = self.card_number.get().replace(" ", "")
        expiry = self.expiry_date.get()
        cvv = self.cvv.get()

        if not card_num.isdigit() or len(card_num) != 16:
            messagebox.showerror("Error", "Invalid card number. Must be 16 digits.")
            return False

        if len(expiry) != 5 or '/' not in expiry:
            messagebox.showerror("Error", "Invalid expiry date. Use MM/YY format.")
            return False

        if not cvv.isdigit() or len(cvv) != 3:
            messagebox.showerror("Error", "Invalid CVV. Must be 3 digits.")
            return False

        return True

    def process_payment(self):

        if not self.validate_card_details():
            return


        success = self.db.update_payment_status(
            self.booking_id,
            "Paid",
            self.payment_method.get()
        )

        if success:
            messagebox.showinfo(
                "Payment Successful!",
                f"✅ Payment of {format_currency(self.amount)} completed!\n"
                f"Method: {self.payment_method.get()}\n"
                f"Booking ID: {self.booking_id}\n\n"
                "Thank you for using CallACab!"
            )
            self.payment_window.destroy()
        else:
            messagebox.showerror("Payment Failed", "Failed to process payment. Please try again.")