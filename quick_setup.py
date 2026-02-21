#!/usr/bin/env python3
"""Quick setup of test data using raw SQL"""
import sqlite3
from datetime import datetime

conn = sqlite3.connect('moveinsync.db')
cur = conn.cursor()

# Insert vehicle
cur.execute('''
INSERT OR IGNORE INTO vehicles 
(vehicle_number, registration_number, make, model, year, capacity, is_active, is_available, created_at)
VALUES ('KA01MV1234', 'KA01MV1234', 'Tata', 'Starbus', 2023, 40, 1, 1, ?)
''', (datetime.now(),))

# Get vehicle ID
cur.execute("SELECT id FROM vehicles WHERE vehicle_number = 'KA01MV1234'")
vehicle_id = cur.fetchone()[0]

# Insert geofence
cur.execute('''
INSERT OR IGNORE INTO geofences
(name, description, fence_type, center_latitude, center_longitude, radius_meters, is_active, trigger_on_enter, trigger_on_exit, created_at)
VALUES ('MoveInsync Office', 'Whitefield office area', 'DROP_POINT', 12.9698, 77.7500, 500.0, 1, 1, 1, ?)
''', (datetime.now(),))

# Insert trip
cur.execute('''
INSERT INTO trips
(trip_code, vehicle_id, driver_id, trip_type, status, start_latitude, start_longitude, end_latitude, end_longitude, scheduled_time, actual_start_time, planned_distance_km, created_at)
VALUES (?, ?, 2, 'PICKUP', 'IN_PROGRESS', 12.9716, 77.5946, 13.0000, 77.6000, ?, ?, 15.0, ?)
''', (f'TRP{datetime.now().strftime("%Y%m%d%H%M%S")}', vehicle_id, datetime.now(), datetime.now(), datetime.now()))

# Get trip ID  
cur.execute("SELECT id FROM trips ORDER BY id DESC LIMIT 1")
trip_id = cur.fetchone()[0]

conn.commit()

print(f"✅ Test data created successfully!")
print(f"   • Vehicle ID: {vehicle_id}")
print(f"   • Trip ID: {trip_id}")
print(f"   • Driver ID: 2 (demodriver)")
print(f"   • Geofence: MoveInsync Office (Whitefield)")

conn.close()
