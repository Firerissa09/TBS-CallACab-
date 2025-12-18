# feedback_system.py

import tkinter as tk
from tkinter import ttk, messagebox
from utils import format_currency


class FeedbackSystem:


    def __init__(self, parent, db, user_info):
        self.parent = parent
        self.db = db
        self.user_info = user_info
        self.customer_id = user_info["id"]

        self.build_ui()

    def build_ui(self):
        for w in self.parent.winfo_children():
            w.destroy()

        frame = ttk.Frame(self.parent, padding=10)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Rate Your Completed Rides",
            font=("Arial", 14, "bold"),
        ).pack(pady=(0, 10))

        self.bookings = self.db.get_rateable_bookings(self.customer_id)

        if not self.bookings:
            tk.Label(
                frame,
                text="No completed rides available for rating.",
                font=("Arial", 11),
                fg="#7f8c8d",
            ).pack(pady=20)
            return

        tk.Label(frame, text="Select booking:").pack(anchor="w")

        options = []
        for b in self.bookings:
            label = (
                f"ID {b['bookingID']} – {b['pickupLocation']} → {b['dropoffLocation']} "
                f"({b['bookingDate']} {b['bookingTime']}) "
                f"{format_currency(b['fare'])}"
            )
            if b.get("drivername"):
                label = f"{label} – {b['drivername']}"
            options.append(label)

        self.booking_var = tk.StringVar(value=options[0])
        self.booking_combo = ttk.Combobox(
            frame,
            textvariable=self.booking_var,
            values=options,
            state="readonly",
            width=80,
        )
        self.booking_combo.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Rating (1–5):").pack(anchor="w", pady=(5, 0))
        self.rating_var = tk.IntVar(value=5)
        rating_frame = tk.Frame(frame)
        rating_frame.pack(anchor="w", pady=(0, 10))
        for i in range(1, 6):
            tk.Radiobutton(
                rating_frame,
                text=str(i),
                variable=self.rating_var,
                value=i,
                font=("Arial", 11),
                fg="#f39c12",
            ).pack(side="left", padx=4)

        tk.Label(frame, text="Feedback (optional but helpful):").pack(
            anchor="w", pady=(5, 0)
        )
        self.comment_text = tk.Text(frame, width=70, height=4, font=("Arial", 10))
        self.comment_text.pack(pady=(0, 10))

        submit_btn = ttk.Button(
            frame, text="Submit Rating", command=self.submit_feedback
        )
        submit_btn.pack(pady=5)

    def submit_feedback(self):
        if not self.bookings or not self.booking_combo.get():
            messagebox.showerror("Error", "Please select a booking to rate.")
            return

        selected = self.booking_combo.get()
        try:
            booking_id_str = selected.split("ID", 1)[1].split("–", 1)[0].strip()
            booking_id = int(booking_id_str)
        except Exception:
            messagebox.showerror("Error", "Could not determine booking ID.")
            return

        rating = self.rating_var.get()
        comment = self.comment_text.get("1.0", "end").strip()

        if rating < 1 or rating > 5:
            messagebox.showerror("Error", "Rating must be between 1 and 5.")
            return

        ok = self.db.save_feedback(booking_id, rating, comment)
        if not ok:
            messagebox.showerror("Error", "Failed to save feedback.")
            return

        messagebox.showinfo("Thank you!", "Thanks for your feedback. It has been recorded.")
        self.build_ui()

