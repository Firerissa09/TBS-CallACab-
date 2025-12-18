#ratings_feedback.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database


class FeedbackSystem:
    def __init__(self, parent, user_info):
        self.parent = parent
        self.user_info = user_info
        self.db = Database()

    def show_feedback_window(self, booking_id=None):

        self.feedback_window = tk.Toplevel(self.parent)
        self.feedback_window.title("Rate Your Ride")
        self.feedback_window.geometry("500x500")
        self.feedback_window.resizable(False, False)

        # Title
        tk.Label(self.feedback_window,
                 text="⭐ RATE YOUR RIDE",
                 font=("Arial", 16, "bold"),
                 fg="#2c3e50").pack(pady=20)


        if self.user_info['type'] == 'customer':
            self.setup_customer_feedback()
        elif self.user_info['type'] == 'admin':
            self.setup_admin_feedback()
        else:
            self.setup_driver_feedback()

    def setup_customer_feedback(self):

        frame = ttk.Frame(self.feedback_window, padding=20)
        frame.pack(fill="both", expand=True)


        bookings = self.db.get_customer_bookings(self.user_info['id'])
        completed_bookings = [b for b in bookings if b['status'] == 'Completed']

        if not completed_bookings:
            tk.Label(frame,
                     text="No completed rides to rate yet.",
                     font=("Arial", 12)).pack(pady=50)
            ttk.Button(frame,
                       text="Close",
                       command=self.feedback_window.destroy).pack()
            return


        tk.Label(frame, text="Select Booking:").pack(anchor="w", pady=5)

        booking_options = []
        for booking in completed_bookings[:5]:
            option = f"Booking #{booking['bookingID']} - {booking['pickupLocation']} to {booking['dropoffLocation']}"
            booking_options.append((booking['bookingID'], option))

        self.selected_booking = tk.StringVar()
        combo_values = [opt[1] for opt in booking_options]
        booking_combo = ttk.Combobox(frame,
                                     textvariable=self.selected_booking,
                                     values=combo_values,
                                     state="readonly",
                                     width=50)
        booking_combo.pack(pady=10)
        if combo_values:
            booking_combo.set(combo_values[0])


        tk.Label(frame, text="Rating:").pack(anchor="w", pady=(20, 5))

        rating_frame = tk.Frame(frame)
        rating_frame.pack(pady=10)

        self.rating = tk.IntVar(value=5)


        stars_frame = tk.Frame(rating_frame)
        stars_frame.pack()

        for i in range(1, 6):
            tk.Label(stars_frame,
                     text="★" if i <= self.rating.get() else "☆",
                     font=("Arial", 24),
                     fg="#f39c12",
                     cursor="hand2").pack(side="left", padx=2)


        tk.Label(rating_frame,
                 text=f"{self.rating.get()}/5",
                 font=("Arial", 14, "bold")).pack()


        tk.Label(frame, text="Feedback:").pack(anchor="w", pady=(20, 5))
        self.feedback_text = tk.Text(frame, width=50, height=6)
        self.feedback_text.pack(pady=10)
        self.feedback_text.insert("1.0", "Great service! ")


        ttk.Button(frame,
                   text="Submit Feedback",
                   command=self.submit_feedback).pack(pady=20)

        self.booking_mapping = {opt[1]: opt[0] for opt in booking_options}

    def setup_admin_feedback(self):
        """Setup feedback viewing for admin"""
        frame = ttk.Frame(self.feedback_window, padding=20)
        frame.pack(fill="both", expand=True)


        feedbacks = self.db.fetch_all("""
                                      SELECT f.feedback_id,
                                             f.booking_id,
                                             f.rating,
                                             f.feedback_text,
                                             f.created_at,
                                             c.name as customer_name,
                                             d.name as driver_name
                                      FROM ride_feedback f
                                               JOIN Booking b ON f.booking_id = b.bookingID
                                               JOIN Customer c ON b.customerID = c.customerID
                                               LEFT JOIN Driver d ON b.driverID = d.driverID
                                      ORDER BY f.created_at DESC LIMIT 20
                                      """)

        if not feedbacks:
            tk.Label(frame,
                     text="No feedback available yet.",
                     font=("Arial", 12)).pack(pady=50)
            ttk.Button(frame,
                       text="Close",
                       command=self.feedback_window.destroy).pack()
            return


        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)


        for i, fb in enumerate(feedbacks):
            fb_frame = ttk.LabelFrame(scrollable_frame,
                                      text=f"Feedback #{fb[0]} - Booking #{fb[1]}",
                                      padding=10)
            fb_frame.pack(fill="x", pady=5, padx=5)


            tk.Label(fb_frame,
                     text=f"Customer: {fb[5]} | Driver: {fb[6] or 'N/A'}",
                     font=("Arial", 10)).pack(anchor="w")


            stars = "★" * fb[2] + "☆" * (5 - fb[2])
            tk.Label(fb_frame,
                     text=stars,
                     font=("Arial", 14),
                     fg="#f39c12").pack(anchor="w", pady=(5, 0))


            tk.Label(fb_frame,
                     text=fb[3],
                     font=("Arial", 10),
                     wraplength=400,
                     justify="left").pack(anchor="w", pady=5)


            tk.Label(fb_frame,
                     text=f"Submitted: {fb[4]}",
                     font=("Arial", 9),
                     fg="gray").pack(anchor="w")

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def setup_driver_feedback(self):

        frame = ttk.Frame(self.feedback_window, padding=20)
        frame.pack(fill="both", expand=True)


        feedbacks = self.db.fetch_all("""
                                      SELECT f.feedback_id,
                                             f.booking_id,
                                             f.rating,
                                             f.feedback_text,
                                             f.created_at,
                                             c.name as customer_name
                                      FROM ride_feedback f
                                               JOIN Booking b ON f.booking_id = b.bookingID
                                               JOIN Customer c ON b.customerID = c.customerID
                                      WHERE b.driverID = ?
                                      ORDER BY f.created_at DESC
                                      """, (self.user_info['id'],))

        if not feedbacks:
            tk.Label(frame,
                     text="No feedback received yet.",
                     font=("Arial", 12)).pack(pady=50)
            ttk.Button(frame,
                       text="Close",
                       command=self.feedback_window.destroy).pack()
            return


        avg_rating = sum(fb[2] for fb in feedbacks) / len(feedbacks)
        tk.Label(frame,
                 text=f"Your Average Rating: {avg_rating:.1f}/5",
                 font=("Arial", 14, "bold"),
                 fg="#f39c12").pack(pady=10)


        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)


        for i, fb in enumerate(feedbacks):
            fb_frame = ttk.LabelFrame(scrollable_frame,
                                      text=f"From: {fb[5]} - Booking #{fb[1]}",
                                      padding=10)
            fb_frame.pack(fill="x", pady=5, padx=5)


            stars = "★" * fb[2] + "☆" * (5 - fb[2])
            tk.Label(fb_frame,
                     text=stars,
                     font=("Arial", 14),
                     fg="#f39c12").pack(anchor="w")


            tk.Label(fb_frame,
                     text=fb[3],
                     font=("Arial", 10),
                     wraplength=400,
                     justify="left").pack(anchor="w", pady=5)


            tk.Label(fb_frame,
                     text=f"Submitted: {fb[4]}",
                     font=("Arial", 9),
                     fg="gray").pack(anchor="w")

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def submit_feedback(self):

        if not hasattr(self, 'booking_mapping'):
            messagebox.showerror("Error", "No booking selected")
            return

        booking_text = self.selected_booking.get()
        booking_id = self.booking_mapping.get(booking_text)

        if not booking_id:
            messagebox.showerror("Error", "Please select a booking")
            return

        rating = self.rating.get()
        feedback_text = self.feedback_text.get("1.0", "end-1c").strip()

        if not feedback_text:
            feedback_text = "No comment provided."


        success = self.db.execute_query("""
                                        INSERT INTO ride_feedback (booking_id, rating, feedback_text, created_at)
                                        VALUES (?, ?, ?, datetime('now'))
                                        """, (booking_id, rating, feedback_text))

        if success:
            messagebox.showinfo("Success", "Thank you for your feedback!")
            self.feedback_window.destroy()
        else:
            messagebox.showerror("Error", "Failed to submit feedback. Please try again.")