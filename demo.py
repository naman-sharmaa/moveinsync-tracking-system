#!/usr/bin/env python3
"""
Complete Demo Script for MoveInsync Vehicle Tracking System
Creates test data and demonstrates all features
"""
import asyncio
import requests
from datetime import datetime, timedelta
import time

BASE_URL = "http://localhost:8000"

# Store authentication token
access_token = None


def register_user():
    """Register a driver user"""
    print("\n1️⃣  Registering driver...")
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
        print(f"✅ Driver registered: {response.json()['username']}")
        return response.json()
    elif response.status_code == 400 and "already registered" in response.json()['detail']:
        print("ℹ️  Driver already exists")
        return {"username": "demodriver"}
    else:
        print(f"❌ Registration failed: {response.json()}")
        return None


def login():
    """Login and get access token"""
    global access_token
    print("\n2️⃣  Logging in...")
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={
            "username": "demodriver",
            "password": "DemoPass123!"
        }
    )
    if response.status_code == 200:
        data = response.json()
        access_token = data['access_token']
        print("✅ Login successful! Token obtained.")
        return True
    else:
        print(f"❌ Login failed: {response.json()}")
        return False


def create_test_data():
    """Create vehicles, geofences, and trips directly in database"""
    print("\n3️⃣  Creating test data (vehicles, geofences, trips)...")
    
    # Import inside function to avoid circular imports
    import subprocess
    import json
    
    # Create test data using a separate script
    result = subprocess.run([
        'python3', '-c', '''
import asyncio
import sys
sys.path.insert(0, "/Users/namansharma/Documents/moveinsync-tracking-system")

async def create_data():
    from app.database import AsyncSessionLocal
    from app.models.vehicle import Vehicle
    from app.models.geofence import Geofence, GeofenceType
    from app.models.trip import Trip, TripStatus, TripType
    from app.models.user import User
    from sqlalchemy import select
    from datetime import datetime
    
    async with AsyncSessionLocal() as session:
        # Get driver user
        result = await session.execute(select(User).where(User.username == "demodriver"))
        driver = result.scalar_one_or_none()
        
        if not driver:
            print("ERROR: Driver not found", file=sys.stderr)
            return
        
        # Create vehicle if not exists
        result = await session.execute(select(Vehicle).where(Vehicle.vehicle_number == "KA01MV1234"))
        vehicle = result.scalar_one_or_none()
        
        if not vehicle:
            vehicle = Vehicle(
                vehicle_number="KA01MV1234",
                registration_number="KA01MV1234",
                make="Tata",
                model="Starbus",
                year=2023,
                capacity=40,
                is_active=True,
                is_available=True
            )
            session.add(vehicle)
            await session.commit()
            await session.refresh(vehicle)
        
        # Create geofence
        result = await session.execute(select(Geofence).where(Geofence.name == "MoveInsync Office"))
        geofence = result.scalar_one_or_none()
        
        if not geofence:
            geofence = Geofence(
                name="MoveInsync Office",
                description="Main office geofence area",
                fence_type=GeofenceType.DESTINATION,
                center_latitude=12.9698,
                center_longitude=77.7500,
                radius_meters=500.0,
                is_active=True,
                trigger_on_enter=True,
                trigger_on_exit=True
            )
            session.add(geofence)
            await session.commit()
        
        # Create active trip if not exists
        result = await session.execute(
            select(Trip).where(
                (Trip.vehicle_id == vehicle.id) & 
                (Trip.status == TripStatus.ACTIVE)
            )
        )
        trip = result.scalar_one_or_none()
        
        if not trip:
            trip = Trip(
                trip_code=f"TRP{datetime.now().strftime(\\'%Y%m%d%H%M%S\\')}",
                vehicle_id=vehicle.id,
                driver_id=driver.id,
                trip_type=TripType.PICKUP,
                status=TripStatus.ACTIVE,
                start_latitude=12.9716,
                start_longitude=77.5946,
                scheduled_time=datetime.now(),
                actual_start_time=datetime.now(),
                planned_distance_km=15.0
            )
            session.add(trip)
            await session.commit()
            await session.refresh(trip)
        
        # Print results
        print(f"{vehicle.id},{trip.id}")

asyncio.run(create_data())
'''
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ Failed to create test data: {result.stderr}")
        return None, None, None
    
    # Parse output
    output = result.stdout.strip().split('\n')[-1]  # Get last line
    if ',' in output:
        vehicle_id, trip_id = output.split(',')
        print(f"✅ Test data created: Vehicle ID={vehicle_id}, Trip ID={trip_id}")
        return int(vehicle_id), int(trip_id), None
    else:
        print("❌ Failed to parse test data")
        return None, None, None


def send_location_updates(vehicle_id, trip_id):
    """Send GPS location updates simulating vehicle movement"""
    print(f"\n4️⃣  Sending GPS location updates for vehicle {vehicle_id}...")
    
    # Simulate route from Koramangala to Whitefield
    locations = [
        {"lat": 12.9716, "lon": 77.5946, "speed": 0},    # Start - Koramangala
        {"lat": 12.9750, "lon": 77.6200, "speed": 35},   # Moving
        {"lat": 12.9780, "lon": 77.6500, "speed": 45},   # Highway
        {"lat": 12.9750, "lon": 77.7000, "speed": 50},   # Near destination
        {"lat": 12.9698, "lon": 77.7500, "speed": 20},   # Entering geofence
        {"lat": 12.9698, "lon": 77.7500, "speed": 0},    # Stopped at destination
    ]
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    for i, loc in enumerate(locations):
        timestamp = datetime.now() + timedelta(seconds=i*10)
        
        response = requests.post(
            f"{BASE_URL}/api/tracking/location",
            headers=headers,
            json={
                "vehicle_id": vehicle_id,
                "trip_id": trip_id,
                "latitude": loc["lat"],
                "longitude": loc["lon"],
                "speed": loc["speed"],
                "timestamp": timestamp.isoformat(),
                "bearing": 90.0,
                "accuracy": 5.0
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✅ Location {i+1}: Lat={loc['lat']:.4f}, Lon={loc['lon']:.4f}, Speed={loc['speed']} km/h")
            if data.get('geofence_event'):
                print(f"     🎯 Geofence Event: {data['geofence_event']}")
            if data.get('trip_auto_closed'):
                print(f"     🏁 Trip Auto-Closed: {data['closure_reason']}")
        else:
            print(f"  ❌ Update {i+1} failed: {response.json()}")
        
        time.sleep(1)  # Small delay between updates


def get_location_history(vehicle_id):
    """Get location history for vehicle"""
    print(f"\n5️⃣  Retrieving location history...")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    response = requests.get(
        f"{BASE_URL}/api/tracking/history/{vehicle_id}?limit=10",
        headers=headers
    )
    
    if response.status_code == 200:
        locations = response.json()
        print(f"✅ Retrieved {len(locations)} location records")
        for loc in locations[:3]:  # Show first 3
            print(f"   • {loc['timestamp']}: ({loc['latitude']:.4f}, {loc['longitude']:.4f}) @ {loc['speed']} km/h")
    else:
        print(f"❌ Failed to retrieve history: {response.json()}")


def get_metrics():
    """Check system metrics"""
    print(f"\n6️⃣  System Metrics...")
    response = requests.get(f"{BASE_URL}/metrics")
    
    if response.status_code == 200:
        metrics = response.text
        # Extract key metrics
        for line in metrics.split('\n'):
            if 'tracking_locations_total' in line and not line.startswith('#'):
                print(f"  📊 {line.strip()}")
            elif 'http_requests_total' in line and 'tracking' in line and not line.startswith('#'):
                print(f"  📊 {line.strip()}")
    else:
        print("❌ Failed to retrieve metrics")


def main():
    """Main demo flow"""
    print("=" * 60)
    print("🚀 MoveInsync Vehicle Tracking System - Complete Demo")
    print("=" * 60)
    
    # Step 1 & 2: Register and login
    user = register_user()
    if not user:
        return
    
    if not login():
        return
    
    # Step 3: Create test data
    vehicle_id, trip_id, geofence = create_test_data()
    if not vehicle_id:
        print("❌ Failed to create test data")
        return
    
    # Step 4: Send location updates
    send_location_updates(vehicle_id, trip_id)
    
    # Step 5: Get history
    get_location_history(vehicle_id)
    
    # Step 6: Check metrics
    get_metrics()
    
    print("\n" + "=" * 60)
    print("✅ Demo Complete!")
    print("=" * 60)
    print("\n📱 Next Steps:")
    print(f"   • API Docs: http://localhost:8000/docs")
    print(f"   • Metrics: http://localhost:8000/metrics")
    print(f"   • Health: http://localhost:8000/health")
    print()


if __name__ == "__main__":
    main()
