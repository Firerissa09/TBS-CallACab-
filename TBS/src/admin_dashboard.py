# admin_dashboard.py

import tkinter as tk
from tkinter import ttk, messagebox

from utils import format_currency
from database import Database

DASH_BG = "#e8f4ff"


class AdminDashboard:

#Senior Admin: everything
#Co‑Admin: drivers
#Senior Manager: feedback
#Junior Manager: bookings

    def __init__(self, root, db: Database, user_info: dict, on_logout):
        self.root = root
        self.db = db
        self.user_info = user_info
        self.on_logout = on_logout
        self.role = user_info.get("full_user_data", {}).get("role", "Senior Admin")

        self.root.title(f"CallACab – Admin ({self.role}) | {user_info['name']}")
        self.root.configure(bg=DASH_BG)
        self.build_ui()


    def build_ui(self):
        self.create_menu_bar()

        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        style = ttk.Style(self.root)
        style.configure("Admin.TFrame", background=DASH_BG)
        self.main_frame.configure(style="Admin.TFrame")

        title = tk.Label(
            self.main_frame,
            text=f"Welcome, {self.user_info['name']} ({self.role})",
            font=("Arial", 14, "bold"),
            bg=DASH_BG,
            fg="black",
        )
        title.pack(pady=10)

        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        if self.role == "Senior Admin":
            cust_frame = ttk.Frame(self.notebook)
            self.notebook.add(cust_frame, text="👥 Customers")
            self.build_customers_tab(cust_frame)

        if self.role in ("Senior Admin", "Co-Admin"):
            drv_frame = ttk.Frame(self.notebook)
            self.notebook.add(drv_frame, text="🚖 Drivers")
            self.build_drivers_tab(drv_frame)

        if self.role in ("Senior Admin", "Junior Manager"):
            book_frame = ttk.Frame(self.notebook)
            self.notebook.add(book_frame, text="📅 Bookings")
            self.build_bookings_tab(book_frame)

        if self.role in ("Senior Admin", "Senior Manager"):
            fb_frame = ttk.Frame(self.notebook)
            self.notebook.add(fb_frame, text="⭐ Feedback")
            self.build_feedback_tab(fb_frame)

        if self.role == "Senior Admin":
            stats_frame = ttk.Frame(self.notebook)
            self.notebook.add(stats_frame, text="📊 Statistics")
            self.build_stats_tab(stats_frame)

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

    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Account", command=self.open_account_window)
        file_menu.add_command(label="Refresh", command=self.refresh)
        file_menu.add_command(label="Logout", command=self.logout)
        file_menu.add_command(label="Exit", command=self.root.quit)

    def logout(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.on_logout()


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
                new_password_hash=new_pw,
            )
            if not ok:
                messagebox.showerror("Error", msg)
                return

            self.user_info["username"] = new_username
            messagebox.showinfo("Success", msg)
            win.destroy()

        ttk.Button(win, text="Save changes", command=save).pack(pady=10)
        username_entry.focus()


    def build_customers_tab(self, parent):
        for child in parent.winfo_children():
            child.destroy()

        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill="both", expand=True)

        columns = ("id", "name", "phone", "email", "address", "username", "verified")
        self.customers_tree = ttk.Treeview(frame, columns=columns, show="headings")
        self.customers_tree.pack(fill="both", expand=True)

        for col in columns:
            self.customers_tree.heading(col, text=col.capitalize())

        customers = self.db.get_all_customers()
        for row in customers:
            self.customers_tree.insert(
                "",
                "end",
                values=(
                    row["customerID"],
                    row["name"],
                    row["phone"],
                    row["email"],
                    row["address"],
                    row["username"],
                    "Yes" if row.get("is_verified", 1) else "No",
                ),
            )

    def build_drivers_tab(self, parent):
        for child in parent.winfo_children():
            child.destroy()

        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill="both", expand=True)

        columns = ("id", "name", "phone", "license", "vehicle", "status", "verified")
        self.drivers_tree = ttk.Treeview(frame, columns=columns, show="headings")
        self.drivers_tree.pack(fill="both", expand=True)

        for col in columns:
            self.drivers_tree.heading(col, text=col.capitalize())

        drivers = self.db.get_all_drivers()
        for row in drivers:
            self.drivers_tree.insert(
                "",
                "end",
                values=(
                    row["driverID"],
                    row["name"],
                    row["phone"],
                    row["licenseNumber"],
                    row["vehicleNumber"],
                    row["status"],
                    "Yes" if row.get("is_verified", 0) else "No",
                ),
            )

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=8)

        ttk.Button(
            btn_frame, text="Verify selected", command=self.verify_selected_driver
        ).pack(side="left", padx=5)
        ttk.Button(
            btn_frame, text="Refresh", command=lambda: self.build_drivers_tab(parent)
        ).pack(side="left", padx=5)

    def verify_selected_driver(self):
        sel = self.drivers_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a driver to verify.")
            return

        driver_id = int(self.drivers_tree.item(sel[0], "values")[0])
        ok = self.db.verify_driver(driver_id)
        if not ok:
            messagebox.showerror("Error", "Failed to verify driver.")
            return

        messagebox.showinfo("Verified", f"Driver {driver_id} verified.")
        parent = self.notebook.nametowidget(self.notebook.tabs()[1])
        self.build_drivers_tab(parent)


    def build_bookings_tab(self, parent):
        for child in parent.winfo_children():
            child.destroy()

        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill="both", expand=True)

        columns = (
            "id",
            "customer",
            "pickup",
            "dropoff",
            "date",
            "time",
            "status",
            "fare",
            "driver",
        )
        self.bookings_tree = ttk.Treeview(frame, columns=columns, show="headings")
        self.bookings_tree.pack(fill="both", expand=True)

        for col in columns:
            self.bookings_tree.heading(col, text=col.capitalize())

        bookings = self.db.get_all_bookings()
        for b in bookings:
            self.bookings_tree.insert(
                "",
                "end",
                values=(
                    b["bookingID"],
                    b["customername"],
                    b["pickupLocation"],
                    b["dropoffLocation"],
                    b["bookingDate"],
                    b["bookingTime"],
                    b["status"],
                    format_currency(b["fare"]),
                    b.get("drivername", ""),
                ),
            )

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=8)

        ttk.Button(
            btn_frame, text="Assign driver", command=self.assign_driver_to_selected
        ).pack(side="left", padx=5)
        ttk.Button(
            btn_frame, text="Refresh", command=lambda: self.build_bookings_tab(parent)
        ).pack(side="left", padx=5)

    def assign_driver_to_selected(self):
        sel = self.bookings_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a booking first.")
            return

        booking_id = int(self.bookings_tree.item(sel[0], "values")[0])
        drivers = self.db.get_available_drivers()
        if not drivers:
            messagebox.showinfo("No drivers", "No available drivers to assign.")
            return

        win = tk.Toplevel(self.root)
        win.title(f"Assign Driver to Booking {booking_id}")
        win.geometry("360x220")

        ttk.Label(win, text="Select driver:").pack(pady=10)
        options = [
            f"{d['driverID']} - {d['name']} ({d['vehicleNumber']})" for d in drivers
        ]
        var = tk.StringVar(value=options[0])
        combo = ttk.Combobox(
            win, textvariable=var, values=options, state="readonly", width=40
        )
        combo.pack(pady=5)

        def do_assign():
            sel_text = var.get()
            driver_id = int(sel_text.split(" - ", 1)[0])

            ok = self.db.assign_driver(booking_id, driver_id)
            if not ok:
                messagebox.showerror("Error", "Failed to assign driver.")
                return

            messagebox.showinfo(
                "Assigned", f"Driver {driver_id} assigned to booking {booking_id}."
            )
            win.destroy()
            parent = self.notebook.nametowidget(self.notebook.tabs()[2])
            self.build_bookings_tab(parent)

        ttk.Button(win, text="Assign", command=do_assign).pack(pady=10)


    def build_feedback_tab(self, parent):
        for child in parent.winfo_children():
            child.destroy()

        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill="both", expand=True)

        columns = ("id", "booking", "customer", "driver", "rating", "comment")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        tree.pack(fill="both", expand=True)

        for col in columns:
            tree.heading(col, text=col.capitalize())

        self.feedback_tree = tree

        feedback = self.db.get_all_feedback()
        for row in feedback:
            tree.insert(
                "",
                "end",
                values=(
                    row["feedback_id"],
                    row["booking_id"],
                    row.get("customer_name", ""),
                    row.get("driver_name", ""),
                    row["rating"],
                    row.get("feedback_text", ""),
                ),
            )

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=8)

        ttk.Button(
            btn_frame, text="Reply", command=self.reply_to_feedback
        ).pack(side="left", padx=5)

    def reply_to_feedback(self):
        sel = self.feedback_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a feedback entry first.")
            return

        values = self.feedback_tree.item(sel[0], "values")
        feedback_id = values[0]

        win = tk.Toplevel(self.root)
        win.title(f"Reply to feedback #{feedback_id}")
        win.geometry("400x250")

        ttk.Label(win, text="Reply to customer:").pack(pady=5)
        text = tk.Text(win, width=45, height=8)
        text.pack(pady=5)

        def send():
            reply = text.get("1.0", "end").strip()
            if not reply:
                messagebox.showerror("Error", "Reply cannot be empty.")
                return
            ok = self.db.set_admin_reply(feedback_id, reply)
            if not ok:
                messagebox.showerror("Error", "Failed to save reply.")
                return
            messagebox.showinfo(
                "Saved", "Reply saved. Customer will see it in My Feedback."
            )
            win.destroy()

            parent = self.notebook.nametowidget(self.notebook.select())
            self.build_feedback_tab(parent)

        ttk.Button(win, text="Send reply", command=send).pack(pady=10)



    def build_stats_tab(self, parent):
        for child in parent.winfo_children():
            child.destroy()

        frame = ttk.Frame(parent, padding=20)
        frame.pack(fill="both", expand=True)

        stats = self.db.get_admin_statistics()

        rows = [
            ("Total customers", stats.get("customers", 0)),
            ("Total drivers", stats.get("drivers", 0)),
            ("Total bookings", stats.get("bookings", 0)),
            ("Completed rides", stats.get("completed", 0)),
            ("Total revenue", format_currency(stats.get("revenue", 0.0))),
        ]

        for label, value in rows:
            row_frame = ttk.Frame(frame)
            row_frame.pack(fill="x", pady=4)
            ttk.Label(row_frame, text=label + ":", width=20, anchor="w").pack(
                side="left"
            )
            ttk.Label(row_frame, text=str(value), font=("Arial", 10, "bold")).pack(
                side="left"
            )


    def refresh(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.__init__(self.root, self.db, self.user_info, self.on_logout)
