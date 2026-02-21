#!/usr/bin/env python3
"""Test location update endpoint"""
import asyncio
from app.database import get_db
from app.services.tracking_service import VehicleTrackingService
from datetime import datetime

async def test_location_update():
    async for db in get_db():
        try:
            tracking_service = VehicleTrackingService(db)
            
            result = await tracking_service.process_location_update(
                vehicle_id=1,
                trip_id=3,
                latitude=12.9716,
                longitude=77.5946,
                speed=45.0,
                timestamp=datetime.fromisoformat("2026-02-22T13:30:00"),
                bearing=90.0,
                accuracy=5.0
            )
            
            print("✅ SUCCESS!")
            print(f"Result: {result}")
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_location_update())
