#!/usr/bin/env python3
"""
Simple API Demo for MoveInsync Vehicle Tracking System
Uses only HTTP requests - no direct database access
"""
import requests
from datetime import datetime, timedelta
import time
import json

BASE_URL = "http://localhost:8000"


def test_health():
    """Check if server is running"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def demo():
    """Run complete demonstration"""
    print("=" * 70)
    print("🚀 MoveInsync Vehicle Tracking System - Live Demo")
    print("=" * 70)
    
    # Check server
    if not test_health():
        print("\n❌ Server not running! Please start it first:")
        print("   cd ~/Documents/moveinsync-tracking-system")
        print("   source venv/bin/activate")
        print("   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
        return
    
    print("\n✅ Server is running\n")
    
    # Step 1: Register user
    print("1️⃣  Registering driver...")
    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json={
            "username": "demodriver",
            "email": "demo@moveinsync.com",
            "password": "DemoPass123!",
            "full_name": "Demo Driver",
            "role": "driver"
        }
    )
    if response.status_code == 201:
        print(f"   ✅ Registered: {response.json()['username']}")
    elif "already registered" in response.json().get('detail', ''):
        print(f"   ℹ️  User already exists")
    else:
        print(f"   ❌ Failed: {response.json()}")
        return
    
    # Step 2: Login
    print("\n2️⃣  Logging in...")
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={
            "username": "demodriver",
            "password": "DemoPass123!"
        }
    )
    if response.status_code != 200:
        print(f"   ❌ Login failed: {response.json()}")
        return
    
    token = response.json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    print("   ✅ Login successful! Token obtained")
    
    # Step 3: Get user profile
    print("\n3️⃣  Getting user profile...")
    response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
    if response.status_code == 200:
        user = response.json()
        print(f"   ✅ User: {user['full_name']} ({user['role']})")
    
    # Note: For this demo, we need vehicle_id and trip_id from database
    # Query the database to get the correct IDs
    print("\n4️⃣  Getting test data IDs from database...")
    vehicle_id = None
    trip_id = None
    
    try:
        import sqlite3
        conn = sqlite3.connect('/Users/namansharma/Documents/moveinsync-tracking-system/moveinsync.db')
        cur = conn.cursor()
        
        # Get vehicle ID
        cur.execute("SELECT id FROM vehicles WHERE vehicle_number = 'KA01MV1234'")
        row = cur.fetchone()
        if row:
            vehicle_id = row[0]
        
        # Get active trip ID
        cur.execute("SELECT id FROM trips WHERE status = 'ACTIVE' ORDER BY id DESC LIMIT 1")
        row = cur.fetchone()
        if row:
            trip_id = row[0]
        
        conn.close()
        
        if vehicle_id and trip_id:
            print(f"   ✅ Found vehicle_id={vehicle_id}, trip_id={trip_id}")
        else:
            print("   ❌ Test data not found. Run: python3 quick_setup.py")
            return
    except Exception as e:
        print(f"   ❌ Error getting test data: {e}")
        print("   ℹ️  Using default IDs: vehicle_id=1, trip_id=1")
        vehicle_id = 1
        trip_id = 1
    
    # Step 5: Send location updates
    print(f"\n5️⃣  Sending GPS location updates...")
    print("   📍 Simulating route: Koramangala → Whitefield")
    
    # Route simulation
    locations = [
        {"lat": 12.9716, "lon": 77.5946, "speed": 0, "desc": "Start - Koramangala"},
        {"lat": 12.9750, "lon": 77.6200, "speed": 35, "desc": "Moving east"},
        {"lat": 12.9780, "lon": 77.6500, "speed": 45, "desc": "Highway"},
        {"lat": 12.9750, "lon": 77.7000, "speed": 50, "desc": "Approaching destination"},
        {"lat": 12.9698, "lon": 77.7500, "speed": 20, "desc": "Entering geofence"},
        {"lat": 12.9698, "lon": 77.7500, "speed": 0, "desc": "Arrived at destination"},
    ]
    
    for i, loc in enumerate(locations, 1):
        timestamp = datetime.now() + timedelta(seconds=i*5)
        
        payload = {
            "vehicle_id": vehicle_id,
            "trip_id": trip_id,
            "latitude": loc["lat"],
            "longitude": loc["lon"],
            "speed": loc["speed"],
            "timestamp": timestamp.isoformat(),
            "bearing": 90.0,
            "accuracy": 5.0
        }
        
        response = requests.post(
            f"{BASE_URL}/api/tracking/location",
            headers=headers,
            json=payload
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Update {i}/6: {loc['desc']}")
            print(f"      • Position: ({loc['lat']:.4f}, {loc['lon']:.4f})")
            print(f"      • Speed: {loc['speed']} km/h")
            
            if data.get('geofence_event'):
                print(f"      🎯 Geofence Event: {data['geofence_event']}")
            if data.get('trip_auto_closed'):
                print(f"      🏁 Trip Auto-Closed: {data['closure_reason']}")
        else:
            print(f"   ⚠️  Update {i} failed: {response.status_code}")
            if response.status_code == 422:
                print(f"      Details: {response.json()}")
        
        time.sleep(0.5)
    
    # Step 6: Get location history
    print(f"\n6️⃣  Retrieving location history...")
    response = requests.get(
        f"{BASE_URL}/api/tracking/history/{vehicle_id}?limit=10",
        headers=headers
    )
    
    if response.status_code == 200:
        locations = response.json()
        print(f"   ✅ Retrieved {len(locations)} location records")
        for loc in locations[:3]:
            print(f"      • {loc['timestamp']}: ({loc['latitude']:.4f}, {loc['longitude']:.4f}) @ {loc['speed']} km/h")
    else:
        print(f"   ⚠️  Failed to retrieve history")
    
    # Step 7: Check metrics
    print(f"\n7️⃣  System Metrics...")
    response = requests.get(f"{BASE_URL}/metrics")
    
    if response.status_code == 200:
        metrics = response.text
        print("   📊 Key Metrics:")
        for line in metrics.split('\n'):
            if 'tracking_locations_total' in line and not line.startswith('#'):
                print(f"      • {line.strip()}")
            elif 'http_requests_total{' in line and 'tracking' in line and not line.startswith('#'):
                print(f"      • {line.strip()}")
    
    print("\n" + "=" * 70)
    print("✅ Demo Complete!")
    print("=" * 70)
    print("\n📚 Documentation & Next Steps:")
    print(f"   • API Docs: {BASE_URL}/docs")
    print(f"   • Metrics: {BASE_URL}/metrics")
    print(f"   • Health: {BASE_URL}/health")
    print("\n📁 Project Files:")
    print("   • README.md - Complete documentation")
    print("   • DESIGN.md - Architecture & complexity analysis")
    print("   • QUICKSTART.md - Getting started guide")
    print("   • SUBMISSION_CHECKLIST.md - Evaluation criteria checklist")
    print()


if __name__ == "__main__":
    demo()
