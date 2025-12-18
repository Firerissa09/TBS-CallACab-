# dashboard.py
from database import Database
from admin_dashboard import AdminDashboard
from driver_dashboard import DriverDashboard
from customer_dashboard import CustomerDashboard
from tkinter import messagebox
import tkinter as tk


class Dashboard:
    def __init__(self, root: tk.Tk, user_info: dict, on_logout):
        self.root = root
        self.user_info = user_info
        self.on_logout = on_logout

        try:
            self.db = Database()
        except Exception as e:
            messagebox.showerror(
                "Database Error",
                f"Cannot connect to database:\n{e}",
            )
            return

        user_type = user_info.get("type", "").lower()

        if user_type == "admin":
            self.root.geometry("1100x700")
            AdminDashboard(self.root, self.db, self.user_info, self.on_logout)
        elif user_type == "driver":
            self.root.geometry("900x600")
            DriverDashboard(self.root, self.db, self.user_info, self.on_logout)
        else:  # customer
            self.root.geometry("900x600")
            CustomerDashboard(self.root, self.db, self.user_info, self.on_logout)
