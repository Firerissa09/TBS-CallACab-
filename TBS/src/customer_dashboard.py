#customer_dashboard.py
import tkinter as tk
from tkinter import ttk, messagebox

from utils import (
    format_currency,
    get_current_date,
    get_current_time,
    calculate_fare,
)
from feedback_system import FeedbackSystem

DASH_BG = "#e8f4ff"


class CustomerDashboard:
    def __init__(self, root, db, user_info, on_logout):
        self.root = root
        self.db = db
        self.user_info = user_info
        self.on_logout = on_logout

        self.root.title(f"CallACab – Customer | {user_info['name']}")
        self.root.configure(bg=DASH_BG)
        self.build_ui()


    def build_ui(self):
        self.create_menu_bar()

        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=5, pady=5)

        style = ttk.Style(self.root)
        style.configure("Customer.TFrame", background=DASH_BG)
        self.main_frame.configure(style="Customer.TFrame")

        title = tk.Label(
            self.main_frame,
            text=f"Welcome, {self.user_info['name']} (Customer)",
            font=("Arial", 14, "bold"),
            bg=DASH_BG,
            fg="black",
        )
        title.pack(pady=10)

        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        book_frame = ttk.Frame(notebook)
        notebook.add(book_frame, text="📞 Book Taxi")
        self.build_booking_tab(book_frame)

        bookings_frame = ttk.Frame(notebook)
        notebook.add(bookings_frame, text="📅 My Bookings")
        self.build_bookings_tab(bookings_frame)

        feedback_frame = ttk.Frame(notebook)
        notebook.add(feedback_frame, text="⭐ Rate Rides")
        self.build_feedback_tab(feedback_frame)

        feedback_list_frame = ttk.Frame(notebook)
        notebook.add(feedback_list_frame, text="📝 My Feedback")
        self.build_my_feedback_tab(feedback_list_frame)

        account_btn = ttk.Button(
            self.main_frame,
            text="Account settings (username/password)",
            command=self.open_account_window,
        )
        account_btn.pack(side="bottom", pady=(0, 5))

        logout_btn = ttk.Button(
            self.main_frame,
            text="Logout",
            command=self.logout,
        )
        logout_btn.pack(side="bottom", pady=(0, 5))

    def logout(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.on_logout()

    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Account", command=self.open_account_window)
        file_menu.add_command(label="Logout", command=self.logout)
        file_menu.add_command(label="Exit", command=self.root.quit)


    def open_account_window(self):
        win = tk.Toplevel(self.root)
        win.title("Update login details")
        win.geometry("420x260")
        win.resizable(False, False)

        tk.Label(
            win,
            text="Update username and password",
            font=("Arial", 12, "bold"),
        ).pack(pady=10)

        outer = ttk.Frame(win, padding=(25, 5, 25, 5))
        outer.pack(fill="both", expand=True)

        form = ttk.Frame(outer)
        form.pack(fill="both", expand=True)

        tk.Label(form, text="New username:").grid(row=0, column=0, sticky="w", pady=5)
        username_var = tk.StringVar(value=self.user_info["username"])
        username_entry = ttk.Entry(form, textvariable=username_var, width=24)
        username_entry.grid(row=0, column=1, pady=5, padx=(10, 0), sticky="w")

        tk.Label(form, text="Current password:").grid(
            row=1, column=0, sticky="w", pady=5
        )
        current_pw_var = tk.StringVar()
        current_pw_entry = ttk.Entry(
            form, textvariable=current_pw_var, width=18, show="•"
        )
        current_pw_entry.grid(row=1, column=1, pady=5, padx=(10, 0), sticky="w")

        tk.Label(form, text="New password:").grid(row=2, column=0, sticky="w", pady=5)
        new_pw_var = tk.StringVar()
        new_pw_entry = ttk.Entry(form, textvariable=new_pw_var, width=18, show="•")
        new_pw_entry.grid(row=2, column=1, pady=5, padx=(10, 0), sticky="w")

        tk.Label(form, text="Confirm new password:").grid(
            row=3, column=0, sticky="w", pady=5
        )
        confirm_pw_var = tk.StringVar()
        confirm_pw_entry = ttk.Entry(
            form, textvariable=confirm_pw_var, width=18, show="•"
        )
        confirm_pw_entry.grid(row=3, column=1, pady=5, padx=(10, 0), sticky="w")

        def toggle_show(entry, btn):
            if entry.cget("show") == "•":
                entry.config(show="")
                btn.config(text="👁‍🗨")
            else:
                entry.config(show="•")
                btn.config(text="👁")

        cur_btn = ttk.Button(
            form,
            text="👁",
            width=2,
            command=lambda: toggle_show(current_pw_entry, cur_btn),
        )
        cur_btn.grid(row=1, column=2, padx=(5, 0))

        new_btn = ttk.Button(
            form,
            text="👁",
            width=2,
            command=lambda: toggle_show(new_pw_entry, new_btn),
        )
        new_btn.grid(row=2, column=2, padx=(5, 0))

        conf_btn = ttk.Button(
            form,
            text="👁",
            width=2,
            command=lambda: toggle_show(confirm_pw_entry, conf_btn),
        )
        conf_btn.grid(row=3, column=2, padx=(5, 0))

        def save():
            new_username = username_var.get().strip()
            current_pw = current_pw_var.get().strip()
            new_pw = new_pw_var.get().strip()
            confirm_pw = confirm_pw_var.get().strip()

            if not new_username or not current_pw or not new_pw or not confirm_pw:
                messagebox.showerror("Error", "Please fill in all fields.")
                return

            if new_pw != confirm_pw:
                messagebox.showerror(
                    "Error", "New password and confirmation do not match."
                )
                return

            user_type = self.user_info["type"]
            user = self.db.check_login(
                self.user_info["username"], current_pw, user_type
            )
            if not user:
                messagebox.showerror("Error", "Current password is incorrect.")
                return

            ok, msg = self.db.update_user_credentials(
                user_type=user_type,
                user_id=self.user_info["id"],
                new_username=new_username,
                new_password_hash=new_pw,  # store plain text to match login check
            )
            if not ok:
                messagebox.showerror("Error", msg)
                return

            self.user_info["username"] = new_username
            messagebox.showinfo("Success", msg)
            win.destroy()

        ttk.Button(win, text="Save changes", command=save).pack(pady=10)
        username_entry.focus()


    def build_booking_tab(self, parent):
        frame = ttk.Frame(parent, padding=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="🚖 Book a Taxi",
            font=("Arial", 16, "bold"),
        ).grid(row=0, column=0, columnspan=2, pady=10)

        tk.Label(frame, text="Pickup Location:").grid(
            row=1, column=0, sticky="w", pady=5
        )
        tk.Label(frame, text="Drop‑off Location:").grid(
            row=2, column=0, sticky="w", pady=5
        )
        tk.Label(frame, text="Date (YYYY‑MM‑DD):").grid(
            row=3, column=0, sticky="w", pady=5
        )
        tk.Label(frame, text="Time (HH:MM):").grid(
            row=4, column=0, sticky="w", pady=5
        )

        locations = self.db.get_locations()
        self.location_names = [loc["name"] for loc in locations]
        self.location_by_name = {loc["name"]: loc for loc in locations}

        self.pickup_var = tk.StringVar()
        self.dropoff_var = tk.StringVar()
        self.date_var = tk.StringVar(value=get_current_date())
        self.time_var = tk.StringVar(value=get_current_time())

        pickup_combo = ttk.Combobox(
            frame,
            textvariable=self.pickup_var,
            values=self.location_names,
            state="readonly",
            width=40,
        )
        dropoff_combo = ttk.Combobox(
            frame,
            textvariable=self.dropoff_var,
            values=self.location_names,
            state="readonly",
            width=40,
        )

        pickup_combo.grid(row=1, column=1, pady=5, padx=10)
        dropoff_combo.grid(row=2, column=1, pady=5, padx=10)

        ttk.Entry(frame, textvariable=self.date_var, width=20).grid(
            row=3, column=1, sticky="w", pady=5, padx=10
        )
        ttk.Entry(frame, textvariable=self.time_var, width=20).grid(
            row=4, column=1, sticky="w", pady=5, padx=10
        )

        tk.Label(frame, text="Payment Method:").grid(
            row=5, column=0, sticky="w", pady=5
        )
        self.payment_method_var = tk.StringVar(value="Cash")
        payment_methods = ["Cash", "Card", "Online"]
        payment_combo = ttk.Combobox(
            frame,
            textvariable=self.payment_method_var,
            values=payment_methods,
            state="readonly",
            width=20,
        )
        payment_combo.grid(row=5, column=1, sticky="w", pady=5, padx=10)

        self.fare_label = tk.Label(
            frame, text="Fare: –", font=("Arial", 11, "bold")
        )
        self.fare_label.grid(row=6, column=0, columnspan=2, pady=10)

        ttk.Button(
            frame,
            text="Calculate Fare",
            command=self.calculate_fare_for_selection,
        ).grid(row=7, column=0, pady=10)
        ttk.Button(
            frame,
            text="Confirm Booking",
            command=self.confirm_booking,
        ).grid(row=7, column=1, pady=10)

    def build_my_feedback_tab(self, parent):
        # clear existing widgets
        for child in parent.winfo_children():
            child.destroy()

        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill="both", expand=True)

        columns = ("id", "booking", "rating", "comment", "reply", "date")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        tree.pack(fill="both", expand=True)

        for col in columns:
            tree.heading(col, text=col.capitalize())

        rows = self.db.get_customer_feedback(self.user_info["id"])
        for r in rows:
            tree.insert(
                "",
                "end",
                values=(
                    r["feedback_id"],
                    r["booking_id"],
                    r["rating"],
                    r.get("feedback_text", ""),
                    r.get("admin_reply", ""),
                    r["created_at"],
                ),
            )

    def calculate_fare_for_selection(self):
        pickup = self.pickup_var.get().strip()
        dropoff = self.dropoff_var.get().strip()

        if not pickup or not dropoff:
            messagebox.showerror("Error", "Please select both pickup and drop‑off.")
            return
        if pickup == dropoff:
            messagebox.showerror(
                "Error", "Pickup and drop‑off locations cannot be the same."
            )
            return

        pickup_loc = self.location_by_name.get(pickup)
        dropoff_loc = self.location_by_name.get(dropoff)
        if not pickup_loc or not dropoff_loc:
            messagebox.showerror("Error", "Invalid locations selected.")
            return

        distance_value = self.db.calculate_distance(
            pickup_loc["locationID"], dropoff_loc["locationID"]
        )

        if isinstance(distance_value, dict):
            miles = float(distance_value.get("distance", 0.0))
        else:
            miles = float(distance_value)

        fare = calculate_fare(distance_value)

        self.current_distance = miles
        self.current_fare = fare
        self.fare_label.config(
            text=f"Fare: {format_currency(fare)}  (approx. {miles:.1f} miles)"
        )

    def confirm_booking(self):
        pickup = self.pickup_var.get().strip()
        dropoff = self.dropoff_var.get().strip()
        date_str = self.date_var.get().strip()
        time_str = self.time_var.get().strip()
        payment_method = self.payment_method_var.get()

        if not pickup or not dropoff or not date_str or not time_str:
            messagebox.showerror("Error", "Please fill in all booking fields.")
            return

        if pickup == dropoff:
            messagebox.showerror(
                "Error", "Pickup and drop‑off locations cannot be the same."
            )
            return

        if not hasattr(self, "current_fare"):
            messagebox.showerror(
                "Error", "Please calculate the fare before confirming booking."
            )
            return

        ok, msg = self.db.create_booking(
            self.user_info["id"],
            pickup,
            dropoff,
            date_str,
            time_str,
            self.current_fare,
            "Cash",
        )
        if not ok:
            messagebox.showerror("Booking Failed", msg)
            return

        messagebox.showinfo("Booking Confirmed", msg)
        self.build_bookings_tab(self.bookings_tab_parent)


    def build_bookings_tab(self, parent):
        self.bookings_tab_parent = parent

        for w in parent.winfo_children():
            w.destroy()

        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame, text="My Bookings", font=("Arial", 14, "bold")
        ).pack(pady=5)

        columns = ("id", "date", "time", "pickup", "dropoff", "status", "fare")
        self.bookings_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.bookings_tree.heading(col, text=col.capitalize())

        self.bookings_tree.column("id", width=60, anchor="center")
        self.bookings_tree.column("date", width=90, anchor="center")
        self.bookings_tree.column("time", width=70, anchor="center")
        self.bookings_tree.column("pickup", width=150)
        self.bookings_tree.column("dropoff", width=150)
        self.bookings_tree.column("status", width=90, anchor="center")
        self.bookings_tree.column("fare", width=80, anchor="e")

        self.bookings_tree.pack(fill="both", expand=True, pady=5)

        bookings = self.db.get_customer_bookings(self.user_info["id"])
        for b in bookings:
            self.bookings_tree.insert(
                "",
                "end",
                values=(
                    b["bookingID"],
                    b["bookingDate"],
                    b["bookingTime"],
                    b["pickupLocation"],
                    b["dropoffLocation"],
                    b["status"],
                    format_currency(b["fare"]),
                ),
            )

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=5)

        ttk.Button(
            btn_frame, text="Cancel Selected", command=self.cancel_selected_booking
        ).pack(side="left", padx=5)

        ttk.Button(
            btn_frame,
            text="Refresh",
            command=lambda: self.build_bookings_tab(parent),
        ).pack(side="left", padx=5)

    def cancel_selected_booking(self):
        sel = self.bookings_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Please select a booking to cancel.")
            return

        booking_id = int(self.bookings_tree.item(sel[0], "values")[0])

        confirm = messagebox.askyesno(
            "Cancel Booking", f"Are you sure you want to cancel booking {booking_id}?"
        )
        if not confirm:
            return

        ok, msg = self.db.cancel_booking(booking_id, self.user_info["id"])
        if not ok:
            messagebox.showerror("Error", msg)
            return

        messagebox.showinfo("Cancelled", msg)
        self.build_bookings_tab(self.bookings_tab_parent)

    def build_feedback_tab(self, parent):
        """Create the Rate Rides tab using the feedback system."""
        # FeedbackSystem must be defined as FeedbackSystem(parent, db, user_info)
        FeedbackSystem(parent, self.db, self.user_info)
