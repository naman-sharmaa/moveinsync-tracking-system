"""
Demo Data Generator
Creates sample data for testing and demonstration
"""
import asyncio
import random
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.models.user import User, UserRole
from app.models.vehicle import Vehicle
from app.models.trip import Trip, TripStatus, TripType
from app.models.geofence import Geofence, GeofenceType
from app.utils.security import SecurityManager
from app.database import Base


# Sample coordinates (Bangalore, India)
SAMPLE_LOCATIONS = [
    {"name": "Electronic City", "lat": 12.8456, "lon": 77.6603},
    {"name": "Whitefield", "lat": 12.9698, "lon": 77.7499},
    {"name": "Koramangala", "lat": 12.9352, "lon": 77.6245},
    {"name": "Indiranagar", "lat": 12.9716, "lon": 77.6412},
    {"name": "HSR Layout", "lat": 12.9121, "lon": 77.6446},
]


async def create_demo_data():
    """Create comprehensive demo data"""
    
    # Create database connection
    engine = create_async_engine(
        "sqlite+aiosqlite:///./moveinsync_demo.db",
        echo=True
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    AsyncSessionLocal = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with AsyncSessionLocal() as session:
        print("🚀 Creating demo data...")
        
        # 1. Create Users
        print("\n1️⃣  Creating users...")
        users = []
        
        # Admin user
        admin = User(
            username="admin",
            email="admin@moveinsync.com",
            hashed_password=SecurityManager.hash_password("admin123"),
            full_name="System Administrator",
            role=UserRole.ADMIN,
            is_active=True
        )
        users.append(admin)
        
        # Drivers
        for i in range(1, 6):
            driver = User(
                username=f"driver{i}",
                email=f"driver{i}@moveinsync.com",
                hashed_password=SecurityManager.hash_password(f"driver{i}123"),
                full_name=f"Driver {i}",
                phone=f"+91-9876543{i:02d}",
                role=UserRole.DRIVER,
                is_active=True
            )
            users.append(driver)
        
        # Operators
        for i in range(1, 3):
            operator = User(
                username=f"operator{i}",
                email=f"operator{i}@moveinsync.com",
                hashed_password=SecurityManager.hash_password(f"operator{i}123"),
                full_name=f"Operator {i}",
                role=UserRole.OPERATOR,
                is_active=True
            )
            users.append(operator)
        
        session.add_all(users)
        await session.commit()
        print(f"   ✓ Created {len(users)} users")
        
        # 2. Create Vehicles
        print("\n2️⃣  Creating vehicles...")
        vehicles = []
        
        vehicle_makes = [
            ("Tata", "Winger"),
            ("Force", "Traveller"),
            ("Maruti", "Eeco"),
            ("Toyota", "Hiace"),
            ("Mahindra", "Bolero"),
        ]
        
        for i, (make, model) in enumerate(vehicle_makes, 1):
            vehicle = Vehicle(
                vehicle_number=f"VEH{i:03d}",
                registration_number=f"KA01{random.randint(1000, 9999)}",
                make=make,
                model=model,
                year=random.randint(2018, 2024),
                capacity=random.choice([10, 12, 14]),
                is_active=True,
                is_available=True
            )
            vehicles.append(vehicle)
        
        session.add_all(vehicles)
        await session.commit()
        print(f"   ✓ Created {len(vehicles)} vehicles")
        
        # 3. Create Geofences
        print("\n3️⃣  Creating geofences...")
        geofences = []
        
        for location in SAMPLE_LOCATIONS:
            # Pickup point
            pickup = Geofence(
                name=f"{location['name']} Pickup",
                description=f"Pickup point at {location['name']}",
                fence_type=GeofenceType.PICKUP_POINT,
                center_latitude=location['lat'],
                center_longitude=location['lon'],
                radius_meters=100.0,
                is_active=True,
                trigger_on_enter=True,
                trigger_on_exit=False
            )
            geofences.append(pickup)
            
            # Drop point (slightly offset)
            drop = Geofence(
                name=f"{location['name']} Drop",
                description=f"Drop point at {location['name']}",
                fence_type=GeofenceType.DROP_POINT,
                center_latitude=location['lat'] + 0.01,
                center_longitude=location['lon'] + 0.01,
                radius_meters=150.0,
                is_active=True,
                trigger_on_enter=True,
                trigger_on_exit=False
            )
            geofences.append(drop)
        
        session.add_all(geofences)
        await session.commit()
        print(f"   ✓ Created {len(geofences)} geofences")
        
        # 4. Create Sample Trips
        print("\n4️⃣  Creating sample trips...")
        trips = []
        
        # Get drivers
        drivers = [u for u in users if u.role == UserRole.DRIVER]
        
        for i in range(10):
            driver = random.choice(drivers)
            vehicle = random.choice(vehicles)
            start_loc = random.choice(SAMPLE_LOCATIONS)
            end_loc = random.choice([l for l in SAMPLE_LOCATIONS if l != start_loc])
            
            scheduled_time = datetime.utcnow() - timedelta(hours=random.randint(1, 24))
            
            trip = Trip(
                trip_code=f"TRIP{i+1:04d}",
                vehicle_id=vehicle.id,
                driver_id=driver.id,
                trip_type=random.choice([TripType.PICKUP, TripType.DROP]),
                status=random.choice([
                    TripStatus.SCHEDULED,
                    TripStatus.IN_PROGRESS,
                    TripStatus.COMPLETED
                ]),
                start_latitude=start_loc['lat'],
                start_longitude=start_loc['lon'],
                end_latitude=end_loc['lat'],
                end_longitude=end_loc['lon'],
                scheduled_time=scheduled_time,
                planned_distance_km=random.uniform(5, 25)
            )
            
            # Set actual times for completed trips
            if trip.status == TripStatus.COMPLETED:
                trip.actual_start_time = scheduled_time
                trip.actual_end_time = scheduled_time + timedelta(minutes=random.randint(20, 60))
                trip.actual_distance_km = trip.planned_distance_km * random.uniform(0.9, 1.1)
            
            trips.append(trip)
        
        session.add_all(trips)
        await session.commit()
        print(f"   ✓ Created {len(trips)} sample trips")
        
        # Summary
        print("\n" + "="*50)
        print("✨ Demo Data Created Successfully!")
        print("="*50)
        print(f"👥 Users:      {len(users)}")
        print(f"🚗 Vehicles:   {len(vehicles)}")
        print(f"📍 Geofences:  {len(geofences)}")
        print(f"🎫 Trips:      {len(trips)}")
        print("\n📝 Login Credentials:")
        print("-" * 50)
        print("Admin:    admin / admin123")
        print("Driver 1: driver1 / driver1123")
        print("Driver 2: driver2 / driver2123")
        print("Operator: operator1 / operator1123")
        print("="*50)
    
    await engine.dispose()


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════╗
    ║   MoveInsync Demo Data Generator           ║
    ║   Vehicle Tracking System                  ║
    ╚════════════════════════════════════════════╝
    """)
    
    asyncio.run(create_demo_data())
