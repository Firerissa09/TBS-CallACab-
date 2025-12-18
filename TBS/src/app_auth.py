"""
Hybrid Application - Uses pre-loaded data + allows new registrations
"""

import tkinter as tk
from tkinter import ttk, messagebox
from database import Database  # Your existing class


class HybridTaxiApp:
    def __init__(self, root):
        self.root = root
        self.db = Database()
        self.current_user = None

        # Show login screen first
        self.show_login_screen()

    def show_login_screen(self):
        """Login screen that uses pre-loaded OR new users"""
        self.clear_window()

        # Title
        tk.Label(self.root, text="🚕 Taxi Booking System",
                 font=("Arial", 16, "bold")).pack(pady=20)
        tk.Label(self.root, text="University of Bedfordshire - Computer Science",
                 font=("Arial", 10)).pack()

        # Login Frame
        frame = ttk.LabelFrame(self.root, text="Login / Use Demo", padding=20)
        frame.pack(pady=30, padx=30)

        # Option 1: Use pre-loaded demo account
        tk.Label(frame, text="Quick Demo (Use Pre-loaded Data):",
                 font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 10))

        demo_frame = tk.Frame(frame)
        demo_frame.pack(fill="x", pady=(0, 20))

        demo_users = [
            ("Customer Demo", "customer"),
            ("Driver Demo", "driver"),
            ("Admin Demo", "admin")
        ]

        for name, role in demo_users:
            tk.Button(demo_frame, text=name,
                      command=lambda r=role: self.use_demo_account(r),
                      width=20).pack(side="left", padx=5)

        # Option 2: Manual login (simulated)
        tk.Label(frame, text="Manual Login (Simulated):",
                 font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 10))

        # Username
        tk.Label(frame, text="Username:").pack(anchor="w")
        self.username_entry = ttk.Entry(frame, width=30)
        self.username_entry.pack(pady=(0, 10))

        # User Type
        tk.Label(frame, text="Login as:").pack(anchor="w")
        self.user_type = ttk.Combobox(frame,
                                      values=["customer", "driver", "admin"],
                                      state="readonly", width=27)
        self.user_type.set("customer")
        self.user_type.pack(pady=(0, 20))

        # Buttons
        btn_frame = tk.Frame(frame)
        btn_frame.pack()

        tk.Button(btn_frame, text="Login (Simulated)",
                  command=self.simulated_login, width=15).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Register New",
                  command=self.show_registration, width=15).pack(side="left", padx=5)

    def use_demo_account(self, role):
        """Use pre-loaded demo account"""
        # Use actual data from your database
        if role == "customer":
            # Get first customer from database
            query = "SELECT * FROM Customer LIMIT 1"
            result = self.db.fetch_all(query)
            if result:
                self.current_user = {
                    'id': result[0]['customerID'],
                    'name': result[0]['name'],
                    'type': 'customer',
                    'email': result[0]['email'],
                    'phone': result[0]['phone']
                }
                self.show_customer_dashboard()

        elif role == "driver":
            # Get first driver
            query = "SELECT * FROM Driver LIMIT 1"
            result = self.db.fetch_all(query)
            if result:
                self.current_user = {
                    'id': result[0]['driverID'],
                    'name': result[0]['name'],
                    'type': 'driver',
                    'status': result[0]['status'],
                    'vehicle': result[0]['vehicleNumber']
                }
                self.show_driver_dashboard()

        elif role == "admin":
            # Get first admin
            query = "SELECT * FROM Admin LIMIT 1"
            result = self.db.fetch_all(query)
            if result:
                self.current_user = {
                    'id': result[0]['adminID'],
                    'name': result[0]['name'],
                    'type': 'admin',
                    'role': result[0]['role']
                }
                self.show_admin_dashboard()

    def simulated_login(self):
        """Simulated login for new users"""
        username = self.username_entry.get().strip()
        user_type = self.user_type.get()

        if not username:
            messagebox.showerror("Error", "Enter a username")
            return

        # Create simulated user (not in database)
        self.current_user = {
            'id': 999,  # Temp ID
            'username': username,
            'type': user_type,
            'name': username.capitalize(),
            'simulated': True  # Mark as simulated
        }

        # Show appropriate dashboard
        if user_type == "customer":
            self.show_customer_dashboard()
        elif user_type == "driver":
            self.show_driver_dashboard()
        elif user_type == "admin":
            self.show_admin_dashboard()

    def show_customer_dashboard(self):
        """Customer dashboard using REAL database data"""
        self.clear_window()

        # Welcome message
        if self.current_user.get('simulated'):
            welcome = f"Welcome, {self.current_user['name']} (Simulated User)"
        else:
            welcome = f"Welcome, {self.current_user['name']} (Pre-loaded Customer)"

        tk.Label(self.root, text=welcome,
                 font=("Arial", 14, "bold")).pack(pady=10)

        # Show REAL data from database
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Tab 1: View All Customers (from database)
        customers_frame = ttk.Frame(notebook)
        notebook.add(customers_frame, text="👥 All Customers (Database)")
        self.show_customers_table(customers_frame)

        # Tab 2: Book a Taxi
        booking_frame = ttk.Frame(notebook)
        notebook.add(booking_frame, text="🚖 Book Taxi")
        self.create_booking_form(booking_frame)

        # Tab 3: View Bookings (from database)
        bookings_frame = ttk.Frame(notebook)
        notebook.add(bookings_frame, text="📅 All Bookings (Database)")
        self.show_bookings_table(bookings_frame)

        # Logout button
        tk.Button(self.root, text="Logout",
                  command=self.show_login_screen).pack(pady=10)

    def show_customers_table(self, parent):
        """Show REAL customers from database"""
        # Get data from database
        query = "SELECT customerID, name, phone, email, address FROM Customer"
        customers = self.db.fetch_all(query)

        # Create table
        columns = ("ID", "Name", "Phone", "Email", "Address")
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        # Add REAL data
        for cust in customers:
            tree.insert("", "end", values=(
                cust['customerID'],
                cust['name'],
                cust['phone'],
                cust['email'],
                cust['address']
            ))

        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Show count
        tk.Label(parent, text=f"Total customers in database: {len(customers)}",
                 font=("Arial", 10)).pack(side="bottom", pady=5)

    def show_bookings_table(self, parent):
        """Show REAL bookings from database"""
        # Get data with joins
        query = """
                SELECT b.bookingID, \
                       c.name as customer, \
                       d.name as driver,
                       b.pickupLocation, \
                       b.dropoffLocation, \
                       b.fare, \
                       b.status
                FROM Booking b
                         LEFT JOIN Customer c ON b.customerID = c.customerID
                         LEFT JOIN Driver d ON b.driverID = d.driverID \
                """
        bookings = self.db.fetch_all(query)

        # Create table
        columns = ("ID", "Customer", "Driver", "Pickup", "Dropoff", "Fare", "Status")
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        # Add REAL data
        for booking in bookings:
            tree.insert("", "end", values=(
                booking['bookingID'],
                booking['customer'],
                booking['driver'] or "Not assigned",
                booking['pickupLocation'],
                booking['dropoffLocation'],
                f"£{booking['fare']}",
                booking['status']
            ))

        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_booking_form(self, parent):
        """Create booking form that adds to database"""
        frame = ttk.LabelFrame(parent, text="New Booking", padding=20)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Pickup
        tk.Label(frame, text="Pickup Location:").grid(row=0, column=0, sticky="w", pady=10)
        self.pickup_entry = ttk.Entry(frame, width=30)
        self.pickup_entry.grid(row=0, column=1, pady=10, padx=(10, 0))

        # Dropoff
        tk.Label(frame, text="Dropoff Location:").grid(row=1, column=0, sticky="w", pady=10)
        self.dropoff_entry = ttk.Entry(frame, width=30)
        self.dropoff_entry.grid(row=1, column=1, pady=10, padx=(10, 0))

        # Fare
        tk.Label(frame, text="Fare (£):").grid(row=2, column=0, sticky="w", pady=10)
        self.fare_entry = ttk.Entry(frame, width=30)
        self.fare_entry.grid(row=2, column=1, pady=10, padx=(10, 0))
        self.fare_entry.insert(0, "15.50")

        # Customer selection (from database)
        tk.Label(frame, text="Customer:").grid(row=3, column=0, sticky="w", pady=10)

        # Get customers from database
        customers = self.db.fetch_all("SELECT customerID, name FROM Customer")
        customer_names = [f"{c['customerID']}: {c['name']}" for c in customers]

        self.customer_combo = ttk.Combobox(frame, values=customer_names,
                                           state="readonly", width=27)
        self.customer_combo.grid(row=3, column=1, pady=10, padx=(10, 0))
        if customer_names:
            self.customer_combo.set(customer_names[0])

        # Book button
        tk.Button(frame, text="Add Booking to Database",
                  command=self.add_booking_to_db, bg="green", fg="white").grid(
            row=4, column=0, columnspan=2, pady=20)

    def add_booking_to_db(self):
        """Add new booking to database"""
        pickup = self.pickup_entry.get().strip()
        dropoff = self.dropoff_entry.get().strip()
        fare = self.fare_entry.get().strip()

        if not pickup or not dropoff or not fare:
            messagebox.showerror("Error", "All fields are required")
            return

        # Get selected customer ID
        selected = self.customer_combo.get()
        customer_id = selected.split(":")[0] if ":" in selected else "1"

        try:
            # Add to database
            query = """
                    INSERT INTO Booking (customerID, pickupLocation, dropoffLocation,
                                         bookingDate, bookingTime, fare, status)
                    VALUES (?, ?, ?, DATE ('now'), TIME ('now'), ?, 'pending') \
                    """

            booking_id = self.db.execute_query(query,
                                               (customer_id, pickup, dropoff, fare))

            if booking_id:
                messagebox.showinfo("Success",
                                    f"Booking added to database!\nBooking ID: {booking_id}")
                # Clear form
                self.pickup_entry.delete(0, tk.END)
                self.dropoff_entry.delete(0, tk.END)
            else:
                messagebox.showerror("Error", "Failed to add booking")

        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def show_driver_dashboard(self):
        """Driver dashboard using REAL data"""
        self.clear_window()

        # Similar to customer but for drivers
        # You can implement this tomorrow

        tk.Label(self.root, text="Driver Dashboard - Coming Tomorrow",
                 font=("Arial", 14, "bold")).pack(pady=100)
        tk.Button(self.root, text="Back to Login",
                  command=self.show_login_screen).pack()

    def show_admin_dashboard(self):
        """Admin dashboard using REAL data"""
        self.clear_window()

        # Similar structure
        tk.Label(self.root, text="Admin Dashboard - Coming Tomorrow",
                 font=("Arial", 14, "bold")).pack(pady=100)
        tk.Button(self.root, text="Back to Login",
                  command=self.show_login_screen).pack()

    def show_registration(self):
        """Show registration form"""
        # You can implement this tomorrow
        messagebox.showinfo("Registration",
                            "Registration feature - To be implemented tomorrow")

    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()


# Main application
if __name__ == "__main__":
    root = tk.Tk()
    root.title("🚕 Taxi Booking System")
    root.geometry("1000x700")

    app = HybridTaxiApp(root)
    root.mainloop()