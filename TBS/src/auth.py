#auth.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
PRIMARY_COLOR = "#2c3e50"
ACCENT_COLOR = "#27ae60"
BG_COLOR = "#ecf0f1"
FONT_MAIN = ("Segoe UI", 11)
FONT_TITLE = ("Segoe UI", 16, "bold")
class AuthSystem:
    def __init__(self, on_login_success):
        self.db = Database()
        self.on_login_success = on_login_success
        self.current_user = None
    def show_login_on_existing_root(self, root: tk.Tk):
        self.login_window = root
        self.login_window.configure(bg=BG_COLOR)
        self.build_login_ui()
    def show_login(self):
        self.login_window = tk.Tk()
        self.login_window.title("CallACab – Login")
        self.login_window.geometry("560x560")
        self.login_window.resizable(True, True)
        self.login_window.configure(bg=BG_COLOR)
        self.center_window(self.login_window)
        self.build_login_ui()
        self.login_window.mainloop()
    def build_login_ui(self):
        for w in self.login_window.winfo_children():
            w.destroy()
        self.login_window.configure(bg=BG_COLOR)
        outer = tk.Frame(self.login_window, bg=BG_COLOR)
        outer.pack(fill="both", expand=True)
        center = tk.Frame(outer, bg=BG_COLOR)
        center.place(relx=0.5, rely=0.45, anchor="center")


        header = tk.Frame(center, bg=BG_COLOR)
        header.pack(fill="x", pady=(10, 10))

        icon_row = tk.Frame(header, bg=BG_COLOR)
        icon_row.pack()
        tk.Label(icon_row, text="🚕", font=("Segoe UI Emoji", 32), bg=BG_COLOR).pack()

        tk.Label(
            header,
            text="CallACab – Taxi Booking System",
            font=FONT_TITLE,
            bg=BG_COLOR,
            fg=PRIMARY_COLOR,
        ).pack()
        tk.Label(
            header,
            text="Log in with your Admin, Driver or Customer account",
            font=("Segoe UI", 9),
            bg=BG_COLOR,
            fg="#555555",
        ).pack(pady=(4, 0))


        card_bg = "light blue"
        label_bg = "green"

        card = tk.Frame(center, bg=card_bg, bd=1, relief="solid")
        card.pack(padx=20, pady=10, fill="both", expand=True)

        inner = tk.Frame(card, bg=card_bg)
        inner.pack(padx=30, pady=25, fill="both", expand=True)


        tk.Label(
            inner, text="Username:", font=FONT_MAIN, bg=label_bg, fg="white"
        ).grid(row=0, column=0, sticky="e", pady=(0, 8), padx=(0, 10))
        self.username_entry = ttk.Entry(inner, width=30, font=FONT_MAIN)
        self.username_entry.grid(row=0, column=1, pady=(0, 8), sticky="w")

        self.username_entry.insert(0, "enter username")
        self.username_entry.config(foreground="#888888")

        def clear_username_placeholder(event):
            if self.username_entry.get() == "enter username":
                self.username_entry.delete(0, tk.END)
                self.username_entry.config(foreground="white")

        def restore_username_placeholder(event):
            if not self.username_entry.get():
                self.username_entry.insert(0, "enter username")
                self.username_entry.config(foreground="#888888")

        self.username_entry.bind("<FocusIn>", clear_username_placeholder)
        self.username_entry.bind("<FocusOut>", restore_username_placeholder)

        tk.Label(
            inner, text="Password:", font=FONT_MAIN, bg=label_bg, fg="white"
        ).grid(row=1, column=0, sticky="e", pady=(0, 8), padx=(0, 10))

        pw_frame = tk.Frame(inner, bg=card_bg)
        pw_frame.grid(row=1, column=1, sticky="w", pady=(0, 8))

        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(
            pw_frame, width=26, show="", textvariable=self.password_var, font=FONT_MAIN
        )
        self.password_entry.pack(side="left", padx=(0, 5))

        pw_toggle_btn = ttk.Button(
            pw_frame,
            text="👁",
            width=3,
            command=lambda: self.toggle_password_visibility(
                self.password_entry, pw_toggle_btn
            ),
        )
        pw_toggle_btn.pack(side="left")

        self.password_entry.insert(0, "enter password")
        self.password_entry.config(foreground="#888888")

        def clear_password_placeholder(event):
            if self.password_entry.get() == "enter password":
                self.password_entry.delete(0, tk.END)
                self.password_entry.config(show="•", foreground="white")

        def restore_password_placeholder(event):
            if not self.password_entry.get():
                self.password_entry.config(show="", foreground="#888888")
                self.password_entry.insert(0, "enter password")

        self.password_entry.bind("<FocusIn>", clear_password_placeholder)
        self.password_entry.bind("<FocusOut>", restore_password_placeholder)

        tk.Label(
            inner, text="Login as:", font=FONT_MAIN, bg=label_bg, fg="white"
        ).grid(row=2, column=0, sticky="e", pady=(8, 0), padx=(0, 10))
        self.user_type = tk.StringVar(value="customer")
        type_frame = tk.Frame(inner, bg=card_bg)
        type_frame.grid(row=2, column=1, sticky="w", pady=(8, 10))

        for utype in ("customer", "driver", "admin"):
            ttk.Radiobutton(
                type_frame,
                text=utype.capitalize(),
                variable=self.user_type,
                value=utype,
            ).pack(side="left", padx=(0, 10))

        btn_frame = tk.Frame(inner, bg=card_bg)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=(20, 10), sticky="ew")
        inner.grid_columnconfigure(0, weight=0)
        inner.grid_columnconfigure(1, weight=1)

        style = ttk.Style(self.login_window)
        style.configure(
            "Accent.TButton",
            font=FONT_MAIN,
            foreground="white",
            background=ACCENT_COLOR,
            padding=(12, 6),
        )
        style.map("Accent.TButton", background=[("active", "#1e874b")])

        style.configure(
            "Secondary.TButton",
            font=FONT_MAIN,
            foreground="white",
            background="#7f8c8d",
            padding=(12, 6),
        )

        login_btn = ttk.Button(
            btn_frame,
            text="Login",
            command=self.login,
            style="Accent.TButton",
        )
        login_btn.pack(side="left", expand=True, fill="x", padx=(0, 6))

        register_btn = ttk.Button(
            btn_frame,
            text="Register",
            command=self.show_register,
            style="Secondary.TButton",
        )
        register_btn.pack(side="left", expand=True, fill="x", padx=(6, 0))

        footer = tk.Label(
            inner,
            text="Use the usernames/passwords stored in your database.",
            font=("Segoe UI", 9),
            bg=card_bg,
            fg="#2c3e50",
        )
        footer.grid(row=4, column=0, columnspan=2, pady=(15, 0))

        self.login_window.bind("<Return>", lambda e: self.login())
        self.username_entry.focus()


    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        user_type = self.user_type.get()

        if (
            not username
            or not password
            or username == "enter username"
            or password == "enter password"
        ):
            messagebox.showerror("Error", "Please enter username and password.")
            return

        user = self.db.check_login(username, password, user_type)
        if not user:
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password.\n\n"
                "Try one of the users you created in DB Browser.",
            )
            return

        if user_type == "driver" and not bool(user.get("is_verified", 0)):
            messagebox.showerror(
                "Login Failed",
                "Your driver account is pending admin approval.\n"
                "Please wait until an admin verifies your account.",
            )
            return

        self.current_user = {
            "id": user["id"],
            "username": user["username"],
            "name": user.get("name", user["username"]),
            "type": user_type,
            "verified": bool(user.get("is_verified", 1)),
            "email": user.get("email", ""),
            "phone": user.get("phone", ""),
            "address": user.get("address", "") if user_type == "customer" else "",
            "full_user_data": user,
        }

        messagebox.showinfo("Login Successful", f"Welcome {self.current_user['name']}!")
        self.on_login_success(self.current_user)


    def show_register(self):

        reg = tk.Toplevel(self.login_window)
        reg.title("CallACab – Register")
        reg.geometry("540x620")
        reg.resizable(False, False)
        reg.configure(bg=BG_COLOR)
        self.center_window(reg)

        tk.Label(
            reg,
            text="Create a New Account",
            font=FONT_TITLE,
            bg=BG_COLOR,
            fg=PRIMARY_COLOR,
        ).pack(pady=15)

        notebook = ttk.Notebook(reg)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        cust_frame = tk.Frame(notebook, bg="white")
        notebook.add(cust_frame, text="Customer")
        self.build_customer_form(cust_frame, reg)

        drv_frame = tk.Frame(notebook, bg="white")
        notebook.add(drv_frame, text="Driver")
        self.build_driver_form(drv_frame, reg)

    def build_customer_form(self, parent, reg_window):
        frame = tk.Frame(parent, bg="white")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        labels = [
            ("Full Name", "full_name"),
            ("Username", "username"),
            ("Email", "email"),
            ("Phone", "phone"),
            ("Address", "address"),
        ]
        self.cust_entries = {}
        row = 0

        for text, key in labels:
            tk.Label(
                frame,
                text=text,
                font=FONT_MAIN,
                bg="white",
                fg="#2c3e50",
            ).grid(row=row, column=0, sticky="w", pady=5)

            if key == "address":
                widget = tk.Text(
                    frame,
                    width=32,
                    height=3,
                    font=FONT_MAIN,
                    bg="#f0f0f0",
                    fg="#000000",
                )
            else:
                widget = ttk.Entry(frame, width=32, font=FONT_MAIN)
            widget.grid(row=row, column=1, pady=5, padx=(10, 0))
            self.cust_entries[key] = widget
            row += 1

        tk.Label(
            frame,
            text="Password",
            font=FONT_MAIN,
            bg="white",
            fg="#2c3e50",
        ).grid(row=row, column=0, sticky="w", pady=5)

        pw_frame = tk.Frame(frame, bg="white")
        pw_frame.grid(row=row, column=1, sticky="w", padx=(10, 0))
        self.cust_pw_var = tk.StringVar()
        pw_entry = ttk.Entry(
            pw_frame, width=28, show="•", textvariable=self.cust_pw_var
        )
        pw_entry.pack(side="left", padx=(0, 5))
        btn = ttk.Button(
            pw_frame,
            text="👁",
            width=3,
            command=lambda: self.toggle_password_visibility(pw_entry, btn),
        )
        btn.pack(side="left")
        row += 1

        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)

        ttk.Button(
            btn_frame,
            text="Confirm Registration",
            style="Accent.TButton",
            command=lambda: self.register_customer(reg_window),
        ).pack(side="left", padx=10)

        ttk.Button(
            btn_frame,
            text="Back",
            command=reg_window.destroy,
        ).pack(side="left", padx=10)

    def register_customer(self, reg_window):
        data = {}
        for key, widget in self.cust_entries.items():
            if isinstance(widget, tk.Text):
                data[key] = widget.get("1.0", "end-1c").strip()
            else:
                data[key] = widget.get().strip()
        data["password"] = self.cust_pw_var.get().strip()

        required = ["full_name", "username", "email", "phone", "address", "password"]
        if any(not data[k] for k in required):
            messagebox.showerror("Error", "Please fill in all fields.")
            return

        ok, msg = self.db.register_customer(
            name=data["full_name"],
            phone=data["phone"],
            email=data["email"],
            address=data["address"],
            username=data["username"],
            password=data["password"],
        )
        if not ok:
            messagebox.showerror("Registration Failed", msg)
            return

        messagebox.showinfo("Success", msg)
        reg_window.destroy()
        self.username_entry.delete(0, tk.END)
        self.username_entry.insert(0, data["username"])
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, data["password"])
        self.user_type.set("customer")

    def build_driver_form(self, parent, reg_window):
        frame = tk.Frame(parent, bg="white")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        labels = [
            ("Full Name", "full_name"),
            ("Username", "username"),
            ("Email", "email"),
            ("Phone", "phone"),
            ("License Number", "license_number"),
            ("Vehicle Number", "vehicle_number"),
            ("Address", "address"),
        ]
        self.driver_entries = {}
        row = 0

        for text, key in labels:
            tk.Label(
                frame,
                text=text,
                font=FONT_MAIN,
                bg="light green",
                fg="#2c3e50",
            ).grid(row=row, column=0, sticky="w", pady=5)

            if key == "address":
                widget = tk.Text(
                    frame,
                    width=32,
                    height=3,
                    font=FONT_MAIN,
                    bg="#f0f0f0",
                    fg="#000000",
                )
            else:
                widget = ttk.Entry(frame, width=32, font=FONT_MAIN)
            widget.grid(row=row, column=1, pady=5, padx=(10, 0))
            self.driver_entries[key] = widget
            row += 1

        tk.Label(
            frame,
            text="Password",
            font=FONT_MAIN,
            bg="light green",
            fg="#2c3e50",
        ).grid(row=row, column=0, sticky="w", pady=5)

        pw_frame = tk.Frame(frame, bg="white")
        pw_frame.grid(row=row, column=1, sticky="w", padx=(10, 0))
        self.driver_pw_var = tk.StringVar()
        pw_entry = ttk.Entry(
            pw_frame, width=28, show="•", textvariable=self.driver_pw_var
        )
        pw_entry.pack(side="left", padx=(0, 5))
        btn = ttk.Button(
            pw_frame,
            text="👁",
            width=3,
            command=lambda: self.toggle_password_visibility(pw_entry, btn),
        )
        btn.pack(side="left")
        row += 1

        tk.Label(
            frame,
            text=(
                "Note: Driver accounts must be verified by an admin\n"
                "before they can receive bookings."
            ),
            bg="white",
            fg="#7f8c8d",
            font=("Segoe UI", 9),
            justify="left",
        ).grid(row=row, column=0, columnspan=2, pady=(5, 15), sticky="w")
        row += 1

        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.grid(row=row, column=0, columnspan=2, pady=10)

        ttk.Button(
            btn_frame,
            text="Confirm Registration",
            style="Accent.TButton",
            command=lambda: self.register_driver(reg_window),
        ).pack(side="left", padx=10)

        ttk.Button(
            btn_frame,
            text="Back",
            command=reg_window.destroy,
        ).pack(side="left", padx=10)

    def register_driver(self, reg_window):
        data = {}
        for key, widget in self.driver_entries.items():
            if isinstance(widget, tk.Text):
                data[key] = widget.get("1.0", "end-1c").strip()
            else:
                data[key] = widget.get().strip()
        data["password"] = self.driver_pw_var.get().strip()

        required = [
            "full_name",
            "username",
            "email",
            "phone",
            "license_number",
            "vehicle_number",
            "address",
            "password",
        ]
        if any(not data[k] for k in required):
            messagebox.showerror("Error", "Please fill in all fields.")
            return

        ok, msg = self.db.register_driver(
            name=data["full_name"],
            phone=data["phone"],
            license_number=data["license_number"],
            vehicle_number=data["vehicle_number"],
            username=data["username"],
            password=data["password"],
        )
        if not ok:
            messagebox.showerror("Registration Failed", msg)
            return

        messagebox.showinfo("Success", msg)
        reg_window.destroy()
        self.username_entry.delete(0, tk.END)
        self.username_entry.insert(0, data["username"])
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, data["password"])
        self.user_type.set("driver")

    def toggle_password_visibility(self, entry, btn):
        if entry.cget("show") == "•":
            entry.config(show="")
            btn.config(text="👁‍🗨")
        else:
            entry.config(show="•")
            btn.config(text="👁")

    def center_window(self, window):
        window.update_idletasks()
        w = window.winfo_width()
        h = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (w // 2)
        y = (window.winfo_screenheight() // 2) - (h // 2)
        window.geometry(f"{w}x{h}+{x}+{y}")
