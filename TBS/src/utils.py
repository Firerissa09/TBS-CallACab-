# utils.py

import tkinter as tk
from tkinter import messagebox
import hashlib
from datetime import datetime, timedelta


def show_login_again():

    pass


def center_window(window):

    window.update_idletasks()
    width = window.winfo_width()
    height = window.winfo_height()
    x = (window.winfo_screenwidth() // 2) - (width // 2)
    y = (window.winfo_screenheight() // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


def validate_email(email):

    return "@" in email and "." in email and len(email) > 5


def validate_phone(phone):

    phone = phone.replace(" ", "").replace("-", "")
    return phone.isdigit() and len(phone) >= 10


def hash_password(password):

    return hashlib.sha256(password.encode()).hexdigest()


def show_error(message):

    messagebox.showerror("Error", message)


def show_success(message):

    messagebox.showinfo("Success", message)


def get_current_time():

    return datetime.now().strftime("%H:%M")


def get_current_date():

    return datetime.now().strftime("%Y-%m-%d")


def format_currency(amount):

    return f"£{amount:.2f}"


def calculate_fare(distance, base_fare=3.50, per_mile=1.00):

    if isinstance(distance, dict):
        distance_miles = float(distance.get("distance", 0.0))
    else:
        distance_miles = float(distance)

    return base_fare + (distance_miles * per_mile)


def calculate_eta(pickup_location, traffic_level="normal"):

    base_time = 10  # minutes
    traffic_factors = {
        "low": 0.8,
        "normal": 1.0,
        "high": 1.5,
        "very_high": 2.0,
    }
    return base_time * traffic_factors.get(traffic_level, 1.0)
