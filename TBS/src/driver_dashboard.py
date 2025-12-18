# driver_dashboard.py

import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from utils import format_currency, hash_password


DASH_BG = "#e8f4ff"


class DriverDashboard:
    def __init__(self, root, db: Database, user_info: dict, on_logout):
        self.root = root
        self.db = db
        self.user_info = user_info
        self.driver_id = user_info["id"]
        self.on_logout = on_logout

        self.root.title(f"CallACab – Driver | {user_info['name']}")
        self.root.configure(bg=DASH_BG)
        self.build_ui()

    def logout(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.on_logout()

    def build_ui(self):
        self.create_menu_bar()

        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        style = ttk.Style(self.root)
        style.configure("Driver.TFrame", background=DASH_BG)
        self.main_frame.configure(style="Driver.TFrame")

        title = tk.Label(
            self.main_frame,
            text=f"Welcome, {self.user_info['name']} (Driver)",
            font=("Arial", 14, "bold"),
            bg=DASH_BG,
            fg="black",
        )
        title.pack(pady=10)

        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        assigned_frame = ttk.Frame(notebook)
        notebook.add(assigned_frame, text="📋 Assigned Rides")
        self.build_assigned_tab(assigned_frame)

        earnings_frame = ttk.Frame(notebook)
        notebook.add(earnings_frame, text="💷 Earnings")
        self.build_earnings_tab(earnings_frame)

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

            pw_hash = hash_password(new_pw)
            ok, msg = self.db.update_user_credentials(
                user_type=user_type,
                user_id=self.user_info["id"],
                new_username=new_username,
                new_password_hash=pw_hash,
            )
            if not ok:
                messagebox.showerror("Error", msg)
                return

            self.user_info["username"] = new_username
            messagebox.showinfo("Success", msg)
            win.destroy()

        ttk.Button(win, text="Save changes", command=save).pack(pady=10)
        username_entry.focus()

    def build_assigned_tab(self, parent):
        self.assigned_parent = parent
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
            "payment",
        )
        self.assigned_tree = ttk.Treeview(frame, columns=columns, show="headings")
        self.assigned_tree.pack(fill="both", expand=True)

        for col in columns:
            self.assigned_tree.heading(col, text=col.capitalize())

        rows = self.db.get_driver_assignments(self.driver_id)
        for row in rows:
            self.assigned_tree.insert(
                "",
                "end",
                values=(
                    row["bookingID"],
                    row["customer_name"],
                    row["pickupLocation"],
                    row["dropoffLocation"],
                    row["bookingDate"],
                    row["bookingTime"],
                    row["status"],
                    format_currency(row["fare"]),
                    row.get("payment_status", "N/A"),
                ),
            )

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)

        ttk.Button(
            btn_frame,
            text="Mark In Progress",
            command=lambda: self.update_selected_status("In Progress"),
        ).pack(side="left", padx=5)
        ttk.Button(
            btn_frame,
            text="Mark Completed",
            command=lambda: self.update_selected_status("Completed"),
        ).pack(side="left", padx=5)

    def update_selected_status(self, status):
        item = self.assigned_tree.selection()
        if not item:
            messagebox.showerror("Error", "Select a booking first.")
            return

        booking_id = self.assigned_tree.item(item[0], "values")[0]
        ok = self.db.update_booking_status(int(booking_id), status)
        if not ok:
            messagebox.showerror("Error", "Failed to update status.")
            return

        messagebox.showinfo("Success", f"Booking #{booking_id} marked as {status}.")
        self.build_assigned_tab(self.assigned_parent)
        if hasattr(self, "earnings_parent"):
            self.build_earnings_tab(self.earnings_parent)

    def build_earnings_tab(self, parent):
        self.earnings_parent = parent
        for child in parent.winfo_children():
            child.destroy()

        frame = ttk.Frame(parent, padding=20)
        frame.pack(fill="both", expand=True)

        rows = self.db.get_driver_assignments(self.driver_id)
        completed = [r for r in rows if r["status"] == "Completed"]
        total_fare = sum(r["fare"] for r in completed)
        driver_earnings = round(total_fare * 0.8, 2)

        tk.Label(frame, text="Completed Rides:", font=("Arial", 11)).pack(anchor="w")
        tk.Label(
            frame, text=str(len(completed)), font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(
            frame, text="Your Earnings (80% of fares):", font=("Arial", 11)
        ).pack(anchor="w")
        tk.Label(
            frame,
            text=format_currency(driver_earnings),
            font=("Arial", 16, "bold"),
            fg="#27ae60",
        ).pack(anchor="w", pady=(0, 10))

    def refresh(self):
        self.build_assigned_tab(self.assigned_parent)
        if hasattr(self, "earnings_parent"):
            self.build_earnings_tab(self.earnings_parent)
