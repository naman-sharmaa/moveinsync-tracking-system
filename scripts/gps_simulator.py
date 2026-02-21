"""
GPS Simulator
Simulates vehicle movement and sends location updates
"""
import asyncio
import random
from datetime import datetime
import httpx
from typing import List, Tuple


class GPSSimulator:
    """Simulates GPS updates for vehicle tracking"""
    
    def __init__(self, base_url: str, access_token: str):
        self.base_url = base_url
        self.access_token = access_token
        self.client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {access_token}"}
        )
    
    def generate_route(
        self,
        start_lat: float,
        start_lon: float,
        end_lat: float,
        end_lon: float,
        steps: int = 20
    ) -> List[Tuple[float, float]]:
        """Generate interpolated route between two points"""
        route = []
        for i in range(steps + 1):
            t = i / steps
            lat = start_lat + (end_lat - start_lat) * t
            lon = start_lon + (end_lon - start_lon) * t
            # Add some randomness to simulate real GPS
            lat += random.uniform(-0.0001, 0.0001)
            lon += random.uniform(-0.0001, 0.0001)
            route.append((lat, lon))
        return route
    
    async def send_location(
        self,
        vehicle_id: int,
        trip_id: int,
        latitude: float,
        longitude: float,
        speed: float
    ):
        """Send location update to API"""
        try:
            response = await self.client.post(
                f"{self.base_url}/api/tracking/location",
                json={
                    "vehicle_id": vehicle_id,
                    "trip_id": trip_id,
                    "latitude": latitude,
                    "longitude": longitude,
                    "speed": speed,
                    "timestamp": datetime.utcnow().isoformat() + "Z"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Vehicle {vehicle_id}: ({latitude:.4f}, {longitude:.4f}) @ {speed:.1f} km/h")
                
                # Check for events
                if data.get("geofence_events"):
                    for event in data["geofence_events"]:
                        print(f"  🎯 Geofence {event['type']}: {event['geofence_name']}")
                
                if data.get("auto_closure_event"):
                    event = data["auto_closure_event"]
                    print(f"  🏁 Trip auto-closed: {event['reason']}")
                
                if data.get("speed_anomaly"):
                    print(f"  ⚠️  Speed anomaly detected!")
            else:
                print(f"✗ Error: {response.status_code} - {response.text}")
        
        except Exception as e:
            print(f"✗ Failed to send location: {str(e)}")
    
    async def simulate_trip(
        self,
        vehicle_id: int,
        trip_id: int,
        start_lat: float,
        start_lon: float,
        end_lat: float,
        end_lon: float,
        update_interval: int = 10
    ):
        """Simulate a complete trip"""
        print(f"\n🚗 Starting trip simulation for Vehicle {vehicle_id}")
        print(f"   From: ({start_lat:.4f}, {start_lon:.4f})")
        print(f"   To:   ({end_lat:.4f}, {end_lon:.4f})")
        print(f"   Updates every {update_interval} seconds\n")
        
        route = self.generate_route(start_lat, start_lon, end_lat, end_lon)
        
        for i, (lat, lon) in enumerate(route):
            # Vary speed realistically
            if i == 0:
                speed = 0  # Starting
            elif i < len(route) - 3:
                speed = random.uniform(25, 50)  # Normal driving
            else:
                speed = random.uniform(5, 15)  # Slowing down
            
            await self.send_location(vehicle_id, trip_id, lat, lon, speed)
            
            # Wait before next update
            if i < len(route) - 1:
                await asyncio.sleep(update_interval)
        
        print(f"\n✅ Trip simulation completed for Vehicle {vehicle_id}\n")
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()


async def main():
    """Run GPS simulation"""
    print("""
    ╔════════════════════════════════════════════╗
    ║     MoveInsync GPS Simulator               ║
    ║     Real-time Location Updates             ║
    ╚════════════════════════════════════════════╝
    """)
    
    # Configuration
    BASE_URL = "http://localhost:8000"
    
    # Login first to get token
    print("🔐 Logging in...")
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/auth/login",
            data={"username": "driver1", "password": "driver1123"}
        )
        
        if response.status_code == 200:
            token = response.json()["access_token"]
            print("✓ Authentication successful\n")
        else:
            print("✗ Login failed. Make sure the server is running and user exists.")
            return
    
    # Initialize simulator
    simulator = GPSSimulator(BASE_URL, token)
    
    # Simulate trips
    trips = [
        {
            "vehicle_id": 1,
            "trip_id": 1,
            "start": (12.8456, 77.6603),  # Electronic City
            "end": (12.9698, 77.7499),     # Whitefield
        },
        {
            "vehicle_id": 2,
            "trip_id": 2,
            "start": (12.9352, 77.6245),  # Koramangala
            "end": (12.9716, 77.6412),     # Indiranagar
        },
    ]
    
    # Run simulations concurrently
    tasks = []
    for trip in trips:
        task = simulator.simulate_trip(
            vehicle_id=trip["vehicle_id"],
            trip_id=trip["trip_id"],
            start_lat=trip["start"][0],
            start_lon=trip["start"][1],
            end_lat=trip["end"][0],
            end_lon=trip["end"][1],
            update_interval=5  # 5 seconds for demo
        )
        tasks.append(task)
    
    await asyncio.gather(*tasks)
    
    await simulator.close()
    print("\n" + "="*50)
    print("🎉 GPS Simulation Complete!")
    print("="*50)


if __name__ == "__main__":
    asyncio.run(main())
