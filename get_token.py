#!/usr/bin/env python3
"""Get authentication token for Swagger UI"""
import requests

print("🔐 Getting authentication token...")
print()

# Login
response = requests.post(
    "http://localhost:8000/api/auth/login",
    data={
        "username": "demodriver",
        "password": "DemoPass123!"
    }
)

if response.status_code == 200:
    data = response.json()
    token = data['access_token']
    
    print("✅ Login successful!")
    print()
    print("=" * 70)
    print("📋 COPY THIS TOKEN FOR SWAGGER UI:")
    print("=" * 70)
    print()
    print(f"Bearer {token}")
    print()
    print("=" * 70)
    print()
    print("📝 HOW TO USE IN SWAGGER:")
    print("1. Go to: http://localhost:8000/docs")
    print("2. Click the green 'Authorize' button (top right)")
    print("3. Paste the token above (including 'Bearer ')")
    print("4. Click 'Authorize' then 'Close'")
    print("5. Now try POST /api/tracking/location again!")
    print()
    
    # Test the token
    print("🧪 Testing token with location update...")
    test_response = requests.post(
        "http://localhost:8000/api/tracking/location",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "vehicle_id": 1,
            "trip_id": 3,
            "latitude": 12.9716,
            "longitude": 77.5946,
            "speed": 45.0,
            "timestamp": "2026-02-22T13:15:00",
            "bearing": 90.0,
            "accuracy": 5.0
        }
    )
    
    print(f"Response code: {test_response.status_code}")
    if test_response.status_code == 200:
        print("✅ Location update SUCCESSFUL!")
        print(f"Response: {test_response.json()}")
    else:
        print(f"❌ Error: {test_response.text}")
    
else:
    print(f"❌ Login failed: {response.status_code}")
    print(response.text)
