#!/usr/bin/env python3
"""
Simple working demo for MoveInsync Vehicle Tracking System
"""
import asyncio
import sys
sys.path.insert(0, '/Users/namansharma/Documents/moveinsync-tracking-system')

from app.database import AsyncSessionLocal
from app.models.vehicle import Vehicle
from app.models.geofence import Geofence, GeofenceType
from app.models.trip import Trip, TripStatus, TripType
from app.models.user import User
from sqlalchemy import select
from datetime import datetime


async def setup_test_data():
    """Create test vehicles, geofences and trips"""
    async with AsyncSessionLocal() as session:
        try:
            # Get demo driver
            result = await session.execute(select(User).where(User.username == "demodriver"))
            driver = result.scalar_one_or_none()
            
            if not driver:
                print("ERROR: Driver 'demodriver' not found. Please register first.")
                return
            
            print(f"✅ Found driver: {driver.username} (ID: {driver.id})")
            
            # Create vehicle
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
                await session.flush()
                print(f"✅ Vehicle created: {vehicle.vehicle_number} (ID: {vehicle.id})")
            else:
                print(f"ℹ️  Vehicle exists: {vehicle.vehicle_number} (ID: {vehicle.id})")
            
            # Create geofence
            result = await session.execute(select(Geofence).where(Geofence.name == "MoveInsync Office"))
            geofence = result.scalar_one_or_none()
            
            if not geofence:
                geofence = Geofence(
                    name="MoveInsync Office",
                    description="Whitefield office area",
                    fence_type=GeofenceType.DESTINATION,
                    center_latitude=12.9698,
                    center_longitude=77.7500,
                    radius_meters=500.0,
                    is_active=True,
                    trigger_on_enter=True,
                    trigger_on_exit=True
                )
                session.add(geofence)
                await session.flush()
                print(f"✅ Geofence created: {geofence.name}")
            else:
                print(f"ℹ️  Geofence exists: {geofence.name}")
            
            # Create trip
            result = await session.execute(
                select(Trip).where(
                    (Trip.vehicle_id == vehicle.id) & 
                    (Trip.status == TripStatus.ACTIVE)
                )
            )
            trip = result.scalar_one_or_none()
            
            if not trip:
                trip = Trip(
                    trip_code=f"TRP{datetime.now().strftime('%Y%m%d%H%M%S')}",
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
                await session.flush()
                print(f"✅ Trip created: {trip.trip_code} (ID: {trip.id})")
            else:
                print(f"ℹ️  Active trip exists: {trip.trip_code} (ID: {trip.id})")
            
            await session.commit()
            print(f"\n📊 Data Summary:")
            print(f"   • Vehicle ID: {vehicle.id}")
            print(f"   • Trip ID: {trip.id}")
            print(f"   • Driver ID: {driver.id}")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    print("=" * 60)
    print("Setting up test data for demo...")
    print("=" * 60)
    asyncio.run(setup_test_data())
