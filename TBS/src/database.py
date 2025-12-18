# database.py
import sqlite3
import os
from tkinter import messagebox
from datetime import datetime
class Database:
    def __init__(self, db_path=None):
        if db_path is None:
            possible_paths = [
                "/Users/clarissapenheiro/Documents/TBS_Database(DBbrowser)/taxi_booking_system.db",
                "TaxiBook.db",
                "TBS_Data.db",
                "TaxiBase.db",
                "CallACab.db",
                os.path.expanduser("~/Documents/TBS_Data.db"),
                os.path.expanduser(
                    "~/Documents/TBS_Database(DBbrowser)/TaxiBook.db"),
                os.path.expanduser(
                    "~/Documents/TBS_Database(DBbrowser)/TaxiBase.db"),]
            for path in possible_paths:
                if os.path.exists(path):
                    db_path = path
                    break
            if db_path is None:
                import tkinter.filedialog as filedialog
                db_path = filedialog.askopenfilename(
                    title="Select your Taxi Booking System Database",
                    filetypes=[("Database files", "*.db"), ("All files", "*.*")],)
                if not db_path:
                    messagebox.showerror("Error", "No database file selected. Exiting.")
                    raise SystemExit
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.ensure_support_tables()
    def executequery(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print("Database error:", e)
            return False
    def fetchone(self, query, params=()):
        self.cursor.execute(query, params)
        row = self.cursor.fetchone()
        return dict(row) if row else None
    def fetchall(self, query, params=()):
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        return [dict(r) for r in rows]
    def close(self):
        self.conn.close()
    def ensure_support_tables(self):
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS ride_feedback (
                feedback_id   INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_id    INTEGER NOT NULL,
                rating        INTEGER NOT NULL,
                feedback_text TEXT,
                admin_reply   TEXT,
                created_at    TEXT NOT NULL,
                FOREIGN KEY (booking_id) REFERENCES booking(bookingID) )
            """)
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Payment (
                paymentID    INTEGER PRIMARY KEY AUTOINCREMENT,
                bookingID    INTEGER NOT NULL,
                amount       REAL NOT NULL,
                method       TEXT NOT NULL,
                status       TEXT NOT NULL,
                payment_date TEXT NOT NULL,
                FOREIGN KEY (bookingID) REFERENCES booking(bookingID)
            )
            """)
        self.conn.commit()
    def check_login(self, username, password, user_type):
        if user_type == "customer":
            sql = """
                SELECT
                    customerID AS id,
                    username,
                    password,
                    name,
                    COALESCE(email,'')   AS email,
                    COALESCE(phone,'')   AS phone,
                    COALESCE(address,'') AS address,
                    COALESCE(is_verified,1) AS is_verified
                FROM Customer
                WHERE username = ? COLLATE NOCASE
            """
        elif user_type == "driver":
            sql = """
                SELECT
                    driverID AS id,
                    username,
                    password,
                    name,
                    COALESCE(phone,'')      AS phone,
                    COALESCE(status,'Offline') AS status,
                    COALESCE(licenseNumber,'') AS licenseNumber,
                    COALESCE(vehicleNumber,'') AS vehicleNumber,
                    COALESCE(rating,0.0)    AS rating,
                    COALESCE(is_verified,0) AS is_verified
                FROM Driver
                WHERE username = ? COLLATE NOCASE
            """
        else:
            sql = """
                SELECT
                    adminID AS id,
                    username,
                    password,
                    COALESCE(name,'')  AS name,
                    COALESCE(email,'') AS email,
                    COALESCE(phone,'') AS phone,
                    COALESCE(is_verified,1) AS is_verified,
                    COALESCE(role,'Senior Admin')  AS role
                FROM Admin
                WHERE username = ? COLLATE NOCASE
            """
        self.cursor.execute(sql, (username,))
        row = self.cursor.fetchone()
        if not row:
            return None
        user = dict(row)
        if user["password"] != password:
            return None
        return user
    def register_customer(self, name, phone, email, address, username, password):
        if self.fetchone(
            "SELECT 1 FROM Customer WHERE username=? COLLATE NOCASE",
            (username,),):
            return False, "Username already exists for a customer."
        ok = self.executequery(
            """
            INSERT INTO Customer
                (name, phone, email, address,
                 username, password, is_verified, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, datetime('now'))
            """,
            (name, phone, email, address, username, password),)
        return (
            ok,
            "Customer registered successfully."
            if ok
            else "Database error while registering customer.",)
    def register_driver(
        self, name, phone, license_number, vehicle_number, username, password):
        if self.fetchone(
            "SELECT 1 FROM Driver WHERE username=? COLLATE NOCASE",
            (username,),):
            return False, "Username already exists for a driver."
        ok = self.executequery(
            """
            INSERT INTO Driver
                (adminID, name, phone, licenseNumber,
                 vehicleNumber, status, rating,
                 username, password, is_verified, created_at)
            VALUES (NULL, ?, ?, ?, ?, 'Offline', 0.0,
                    ?, ?, 0, datetime('now'))
            """,
            (name, phone, license_number, vehicle_number, username, password),)
        return (
            ok,
            "Driver registered successfully and awaits admin approval."
            if ok
            else "Database error while registering driver.",)
    def get_locations(self):
        try:
            self.cursor.execute(
                """
                SELECT locationID, name, type, area
                FROM BedfordLocations
                ORDER BY area, name
                """)
            rows = self.cursor.fetchall()
            return [dict(r) for r in rows]
        except sqlite3.Error:
            return []
    def calculate_distance(self, pickup_id, dropoff_id):
        try:
            self.cursor.execute(
                """
                SELECT distance_miles
                FROM LocationDistances
                WHERE (fromLocationID = ? AND toLocationID = ?)
                   OR (fromLocationID = ? AND toLocationID = ?)
                LIMIT 1
                """,
                (pickup_id, dropoff_id, dropoff_id, pickup_id),)
            row = self.cursor.fetchone()
            if row:
                return {"distance_miles": float(row["distance_miles"])}
            return {"distance_miles": 1.0}
        except sqlite3.Error:
            return {"distance_miles": 1.0}
    def create_booking(
        self,
        customer_id,
        pickup,
        dropoff,
        booking_date,
        booking_time,
        fare,
        payment_method,
    ):
        try:
            self.cursor.execute(
                """
                INSERT INTO booking
                    (customerID, pickupLocation, dropoffLocation,
                     bookingDate, bookingTime, status,
                     fare, driverID)
                VALUES (?, ?, ?, ?, ?, 'Pending',
                        ?, NULL)
                """,
                (
                    customer_id,
                    pickup,
                    dropoff,
                    booking_date,
                    booking_time,
                    fare,
                ),
            )
            booking_id = self.cursor.lastrowid
            self.conn.commit()
            return True, f"Booking created successfully. ID {booking_id}"
        except Exception as e:
            return False, f"Failed to create booking: {e}"

    def get_customer_bookings(self, customer_id):
        try:
            self.cursor.execute(
                """
                SELECT bookingID, customerID,
                       pickupLocation, dropoffLocation,
                       bookingDate, bookingTime, status,
                       fare, driverID
                FROM booking
                WHERE customerID = ?
                ORDER BY bookingDate DESC, bookingTime DESC
                """,
                (customer_id,),
            )
            rows = self.cursor.fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["payment_status"] = "N/A"
                result.append(d)
            return result
        except sqlite3.Error:
            return []

    def get_all_bookings(self):
        """Admin: list all bookings with customer/driver names."""
        try:
            self.cursor.execute(
                """
                SELECT b.bookingID,
                       b.customerID,
                       c.name AS customername,
                       b.pickupLocation,
                       b.dropoffLocation,
                       b.bookingDate,
                       b.bookingTime,
                       b.status,
                       b.fare,
                       b.driverID,
                       d.name AS drivername
                FROM booking b
                         LEFT JOIN Customer c ON b.customerID = c.customerID
                         LEFT JOIN Driver d ON b.driverID = d.driverID
                ORDER BY b.bookingDate DESC, b.bookingTime DESC
                """
            )
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception:
            return []

    def assign_driver(self, booking_id, driver_id):
        return self.executequery(
            """
            UPDATE booking
            SET driverID = ?,
                status   = 'Confirmed'
            WHERE bookingID = ?
            """,
            (driver_id, booking_id),
        )

    def get_driver_assignments(self, driver_id):
        rows = self.fetchall(
            """
            SELECT bookingID,
                   customerID AS customer_name,
                   pickupLocation, dropoffLocation,
                   bookingDate, bookingTime, status,
                   fare
            FROM booking
            WHERE driverID = ?
            ORDER BY bookingDate DESC, bookingTime DESC
            """,
            (driver_id,),
        )
        for r in rows:
            r["payment_status"] = "N/A"
        return rows

    def update_booking_status(self, booking_id, status):
        return self.executequery(
            "UPDATE booking SET status=? WHERE bookingID=?",
            (status, booking_id),
        )

    def cancel_booking(self, booking_id, customer_id):
        return self.executequery(
            """
            UPDATE booking
            SET status='Cancelled'
            WHERE bookingID=? AND customerID=?
              AND status IN ('Pending','Confirmed')
            """,
            (booking_id, customer_id),
        )


    def get_all_customers(self):
        return self.fetchall(
            """
            SELECT customerID, name, phone, email, address,
                   username, COALESCE(is_verified,1) AS is_verified
            FROM Customer
            ORDER BY customerID
            """
        )

    def get_all_drivers(self):
        return self.fetchall(
            """
            SELECT driverID, name, phone,
                   licenseNumber, vehicleNumber,
                   status, rating, username,
                   COALESCE(is_verified,0) AS is_verified
            FROM Driver
            ORDER BY driverID
            """
        )

    def get_available_drivers(self):
        return self.fetchall(
            """
            SELECT driverID, name, phone, licenseNumber, vehicleNumber,
                   status, rating, username, COALESCE(is_verified,0) AS is_verified
            FROM Driver
            WHERE status = 'Available' AND COALESCE(is_verified,0) = 1
            ORDER BY name
            """
        )

    def verify_driver(self, driver_id):
        ok = self.executequery(
            """
            UPDATE Driver
            SET is_verified = 1,
                status      = 'Available'
            WHERE driverID = ?
            """,
            (driver_id,),
        )
        return ok
    def update_payment_status(self, booking_id, status, method):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return self.executequery(
            """
            INSERT INTO Payment (bookingID, amount, method, status, payment_date)
            SELECT bookingID, fare, ?, ?, ?
            FROM booking WHERE bookingID=?
            """,
            (method, status, now, booking_id),
        )
    def save_feedback(self, booking_id, rating, feedback_text):
        return self.executequery(
            """
            INSERT INTO ride_feedback (booking_id, rating, feedback_text, created_at)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (booking_id, rating, feedback_text),
        )
    def get_all_feedback(self):
        return self.fetchall(
            """
            SELECT f.feedback_id, f.booking_id, f.rating,
                   f.feedback_text, f.admin_reply, f.created_at,
                   c.name AS customer_name,
                   d.name AS driver_name
            FROM ride_feedback f
            JOIN booking  b ON f.booking_id = b.bookingID
            JOIN Customer c ON b.customerID = c.customerID
            LEFT JOIN Driver d ON b.driverID = d.driverID
            ORDER BY f.created_at DESC
            """
        )
    def get_driver_feedback(self, driver_id):
        return self.fetchall(
            """
            SELECT f.feedback_id, f.booking_id, f.rating,
                   f.feedback_text, f.admin_reply, f.created_at,
                   c.name AS customer_name
            FROM ride_feedback f
            JOIN booking  b ON f.booking_id = b.bookingID
            JOIN Customer c ON b.customerID = c.customerID
            WHERE b.driverID = ?
            ORDER BY f.created_at DESC
            """,
            (driver_id,),
        )
    def get_customer_feedback(self, customer_id):
        return self.fetchall(
            """
            SELECT f.feedback_id, f.booking_id, f.rating,
                   f.feedback_text, f.admin_reply, f.created_at
            FROM ride_feedback f
            JOIN booking b ON f.booking_id = b.bookingID
            WHERE b.customerID = ?
            ORDER BY f.created_at DESC
            """,
            (customer_id,),
        )

    def set_admin_reply(self, feedback_id, reply_text):
        return self.executequery(
            """
            UPDATE ride_feedback
            SET admin_reply = ?
            WHERE feedback_id = ?
            """,
            (reply_text, feedback_id),
        )

    def get_rateable_bookings(self, customer_id):
        """
        Completed bookings for a customer that do not yet have feedback.
        Used by the Rate Rides tab.
        """
        try:
            self.cursor.execute(
                """
                SELECT b.bookingID,
                       b.pickupLocation,
                       b.dropoffLocation,
                       b.bookingDate,
                       b.bookingTime,
                       b.fare,
                       d.name AS driver_name
                FROM booking b
                LEFT JOIN Driver d ON b.driverID = d.driverID
                WHERE b.customerID = ?
                  AND b.status = 'Completed'
                  AND NOT EXISTS (
                      SELECT 1
                      FROM ride_feedback f
                      WHERE f.booking_id = b.bookingID
                  )
                ORDER BY b.bookingDate DESC, b.bookingTime DESC
                """,
                (customer_id,),
            )
            rows = self.cursor.fetchall()
            return [dict(r) for r in rows]
        except Exception as e:
            print("get_rateable_bookings error:", e)
            return []



    def get_statistics(self):
        stats = {}

        row = self.fetchone("SELECT COUNT(*) AS c FROM Customer")
        stats["total_customers"] = row["c"] if row else 0

        row = self.fetchone(
            "SELECT COUNT(*) AS c FROM Driver WHERE status='Available'"
        )
        stats["active_drivers"] = row["c"] if row else 0

        row = self.fetchone("SELECT COUNT(*) AS c FROM booking")
        stats["total_bookings"] = row["c"] if row else 0

        row = self.fetchone(
            "SELECT COUNT(*) AS c FROM booking WHERE status='Completed'"
        )
        stats["completed_bookings"] = row["c"] if row else 0

        row = self.fetchone(
            "SELECT COALESCE(SUM(fare),0) AS s FROM booking WHERE status='Completed'"
        )
        stats["total_revenue"] = row["s"] if row else 0

        today = datetime.now().strftime("%Y-%m-%d")
        row = self.fetchone(
            "SELECT COUNT(*) AS c FROM booking WHERE bookingDate=?",
            (today,),
        )
        stats["today_bookings"] = row["c"] if row else 0

        return stats

    def update_user_credentials(self, user_type, user_id, new_username, new_password_hash):

        table_map = {
            "admin": "admin",
            "driver": "driver",
            "customer": "customer",
        }

        id_column_map = {
            "admin": "adminID",
            "driver": "driverID",
            "customer": "customerID",
        }

        table = table_map.get(user_type)
        id_col = id_column_map.get(user_type)
        if not table or not id_col:
            return False, "Unknown user type."


        exists = self.fetchone(
            f"SELECT 1 FROM {table} WHERE username=? AND {id_col}<>?",
            (new_username, user_id),
        )
        if exists:
            return False, "That username is already taken."


        ok = self.executequery(
            f"UPDATE {table} SET username=?, password=? WHERE {id_col}=?",
            (new_username, new_password_hash, user_id),
        )

        if not ok:
            return False, "Failed to update credentials."

        return True, "Login details updated successfully."



