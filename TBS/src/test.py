# find_db.py
from pathlib import Path
import os

possible_locations = [
    # Try your actual DB Browser location
    Path("/Users/clarissapenheiro/Documents/TBS_Database(DBbrowser)/taxi_booking_system.db"),
    Path("/Users/clarissapenheiro/Documents/TBS_Database(DBbrowser)/Taxi"),
    Path("/Users/clarissapenheiro/Documents/TBS_Database(DBbrowser)/TaxiBase"),
    Path("/Users/clarissapenheiro/Documents/TBS_Database(DBbrowser)/TaxiBook"),
    # Try TBS folder
    Path(__file__).parent.parent / "Database" / "taxi_booking_system.db",
]

print("🔍 Searching for database file...")
for location in possible_locations:
    if location.exists():
        print(f"✅ FOUND: {location}")
        # Check if it has data
        import sqlite3
        conn = sqlite3.connect(str(location))
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"   Tables: {len(tables)}")
        conn.close()
        break
else:
    print("❌ No database found in expected locations")
    print("Current working directory:", os.getcwd())
    print("Files in Database folder:", list((Path(__file__).parent.parent / "Database").glob("*")))
from database import Database

db = Database()
locations = db.get_bedford_locations()
print(f"Found {len(locations)} Bedford locations")
if locations:
    print("First location:", locations[0]['name'])


def debug_bedford_locations(self):
    """Debug method to check Bedford locations"""
    locations = self.db.get_bedford_locations()
    print(f"DEBUG: {len(locations)} locations found")
    for loc in locations:
        print(f"  - {loc['name']} (ID: {loc['locationID']})")

    # Call this in create_booking_form:
    # self.debug_bedford_locations()
    # test_bedford.py
    from database import Database

    db = Database()
    locations = db.get_bedford_locations()
    print(f"\nFound {len(locations)} Bedford locations")

    if locations:
        print("\nFirst 5 locations:")
        for loc in locations[:5]:
            print(f"  - {loc['name']} ({loc['type']})")
    else:
        print("\n❌ No locations found! You need to:")
        print("   1. Open your database in DB Browser")
        print("   2. Run the Bedford locations SQL script")
        print("   3. Make sure BedfordLocations table exists")
    # test_database_fix.py
    from database import Database

    print("🔧 Testing Database Fix...")
    print("=" * 50)

    db = Database()

    # Debug tables
    db.debug_database_tables()

    # Test Bedford locations
    locations = db.get_bedford_locations()
    print(f"\n📊 Bedford locations: {len(locations)}")

    if locations:
        print("\n✅ SUCCESS! Found Bedford locations:")
        for loc in locations[:3]:  # Show first 3
            print(f"  - {loc['name']} ({loc['type']})")
    else:
        print("\n❌ FAILED! No Bedford locations found.")
        print("\n💡 You need to:")
        print("   1. Open your database in DB Browser")
        print("   2. Go to the 'Execute SQL' tab")
        print("   3. Run this SQL:")
        print("""
              CREATE TABLE IF NOT EXISTS BedfordLocations
              (
                  locationID
                  INTEGER
                  PRIMARY
                  KEY
                  AUTOINCREMENT,
                  name
                  VARCHAR
              (
                  255
              ) NOT NULL,
                  type VARCHAR
              (
                  50
              ),
                  area VARCHAR
              (
                  50
              )
                  );

              INSERT INTO BedfordLocations (name, type, area)
              VALUES ('Bedford College', 'College', 'Bedford Town Centre'),
                     ('Bedford Railway Station', 'Transport', 'Bedford Town Centre'),
                     ('Bedford Hospital', 'Hospital', 'Bedford');
              """)