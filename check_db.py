#!/usr/bin/env python3
"""Check database status"""
import sqlite3

conn = sqlite3.connect('moveinsync.db')
cur = conn.cursor()

print('📊 Current Database Status:')
print('=' * 50)

# Users
cur.execute('SELECT COUNT(*) FROM users')
user_count = cur.fetchone()[0]
print(f'👥 Users: {user_count}')
if user_count > 0:
    cur.execute('SELECT username, role FROM users')
    for u in cur.fetchall()[:3]:
        print(f'   • {u[0]} ({u[1]})')

# Vehicles
cur.execute('SELECT COUNT(*) FROM vehicles')
vehicle_count = cur.fetchone()[0]
print(f'\n🚗 Vehicles: {vehicle_count}')
if vehicle_count > 0:
    cur.execute('SELECT id, vehicle_number FROM vehicles')
    for v in cur.fetchall():
        print(f'   • ID={v[0]}, Number={v[1]}')

# Trips
cur.execute('SELECT COUNT(*) FROM trips WHERE status="ACTIVE"')
trip_count = cur.fetchone()[0]
print(f'\n🗺️  Active Trips: {trip_count}')
if trip_count > 0:
    cur.execute('SELECT id, trip_code, vehicle_id FROM trips WHERE status="ACTIVE"')
    for t in cur.fetchall()[:3]:
        print(f'   • ID={t[0]}, Code={t[1]}, Vehicle={t[2]}')

# Geofences
cur.execute('SELECT COUNT(*) FROM geofences')
geo_count = cur.fetchone()[0]
print(f'\n📍 Geofences: {geo_count}')
if geo_count > 0:
    cur.execute('SELECT name, fence_type FROM geofences')
    for g in cur.fetchall():
        print(f'   • {g[0]} ({g[1]})')

conn.close()
print('\n' + '=' * 50)
print('✅ Database ready for testing!')
print('\n📝 For Swagger testing, use these IDs in your requests')
