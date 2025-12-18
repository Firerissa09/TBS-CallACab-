#setup_databse.py

from database import Database
def create_missing_tables():
    db = Database()
    conn = db.connect()
    cursor = conn.cursor()


    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS ride_feedback
                   (
                       feedback_id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       booking_id
                       INTEGER
                       NOT
                       NULL,
                       rating
                       INTEGER
                       NOT
                       NULL
                       CHECK
                   (
                       rating
                       >=
                       1
                       AND
                       rating
                       <=
                       5
                   ),
                       feedback_text TEXT,
                       created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                       FOREIGN KEY
                   (
                       booking_id
                   ) REFERENCES Booking
                   (
                       bookingID
                   )
                       )
                   """)


    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS LocationDistances
                   (
                       distanceID
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       fromLocationID
                       INTEGER
                       NOT
                       NULL,
                       toLocationID
                       INTEGER
                       NOT
                       NULL,
                       distance_miles
                       DECIMAL
                   (
                       5,
                       2
                   ) NOT NULL,
                       FOREIGN KEY
                   (
                       fromLocationID
                   ) REFERENCES BedfordLocations
                   (
                       locationID
                   ),
                       FOREIGN KEY
                   (
                       toLocationID
                   ) REFERENCES BedfordLocations
                   (
                       locationID
                   ),
                       UNIQUE
                   (
                       fromLocationID,
                       toLocationID
                   )
                       )
                   """)

    conn.commit()
    conn.close()
    print("✅ Missing tables created successfully!")


if __name__ == "__main__":
    create_missing_tables()