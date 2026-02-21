#!/usr/bin/env python3
"""
Manually initialize the database with all tables
"""
import asyncio
from app.database import Base, engine
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.trip import Trip
from app.models.location import VehicleLocation
from app.models.geofence import Geofence

async def init_database():
    """Create all database tables"""
    print("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)  # Drop existing tables
        await conn.run_sync(Base.metadata.create_all)  # Create all tables
    
    print("✅ Database tables created successfully!")
    
    # List all tables
    import sqlite3
    conn = sqlite3.connect('moveinsync.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f"\nTables in database:")
    for table in tables:
        print(f"   • {table[0]}")
    conn.close()

if __name__ == "__main__":
    asyncio.run(init_database())
