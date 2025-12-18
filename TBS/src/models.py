#model.py

class User:
    def __init__(self, user_id, username, name, user_type, email="", phone="", address=""):
        self.user_id = user_id
        self.username = username
        self.name = name
        self.user_type = user_type
        self.email = email
        self.phone = phone
        self.address = address
        self.is_verified = False

class Customer(User):
    def __init__(self, user_id, username, name, email, phone, address):
        super().__init__(user_id, username, name, 'customer', email, phone, address)

class Driver(User):
    def __init__(self, user_id, username, name, email, phone, license_number, vehicle_number, rating=0.0):
        super().__init__(user_id, username, name, 'driver', email, phone)
        self.license_number = license_number
        self.vehicle_number = vehicle_number
        self.rating = rating
        self.status = "Offline"
        self.is_verified = False

class Admin(User):
    def __init__(self, user_id, username, name, email, phone, role):
        super().__init__(user_id, username, name, 'admin', email, phone)
        self.role = role
        self.is_verified = True

class Location:
    def __init__(self, location_id, name, location_type, area):
        self.location_id = location_id
        self.name = name
        self.type = location_type
        self.area = area

class Booking:
    def __init__(self, booking_id, customer_id, driver_id, pickup_location, dropoff_location,
                 booking_date, booking_time, status, fare, created_at):
        self.booking_id = booking_id
        self.customer_id = customer_id
        self.driver_id = driver_id
        self.pickup_location = pickup_location
        self.dropoff_location = dropoff_location
        self.booking_date = booking_date
        self.booking_time = booking_time
        self.status = status
        self.fare = fare
        self.created_at = created_at

class Payment:
    def __init__(self, payment_id, booking_id, amount, method, status, payment_date):
        self.payment_id = payment_id
        self.booking_id = booking_id
        self.amount = amount
        self.method = method
        self.status = status
        self.payment_date = payment_date