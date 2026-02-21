#!/bin/bash

# MoveInsync Vehicle Tracking System - API Demo
# This script demonstrates all key features

BASE_URL="http://localhost:8000"

echo "🚀 MoveInsync Vehicle Tracking System - API Test"
echo "=================================================="
echo ""

# 1. Register a new user
echo "1️⃣  Registering new user..."
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndriver",
    "email": "driver@moveinsync.com",
    "password": "SecurePass123!",
    "full_name": "John Driver",
    "role": "driver"
  }')
echo "Response: $REGISTER_RESPONSE"
echo ""

# 2. Login to get access token
echo "2️⃣  Logging in..."
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=johndriver&password=SecurePass123!")

ACCESS_TOKEN=$(echo $LOGIN_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)

if [ -z "$ACCESS_TOKEN" ]; then
  echo "❌ Login failed. Response: $LOGIN_RESPONSE"
  exit 1
fi

echo "✅ Login successful! Token obtained."
echo ""

# 3. Get user profile
echo "3️⃣  Getting user profile..."
curl -s -X GET "$BASE_URL/api/auth/me" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | python3 -m json.tool
echo ""

# 4. Send location update
echo "4️⃣  Sending vehicle location update..."
LOCATION_RESPONSE=$(curl -s -X POST "$BASE_URL/api/tracking/location" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "KA01AB1234",
    "latitude": 12.9716,
    "longitude": 77.5946,
    "speed": 45.5,
    "heading": 180.0,
    "accuracy": 5.0
  }')
echo "$LOCATION_RESPONSE" | python3 -m json.tool
echo ""

# 5. Get location history
echo "5️⃣  Retrieving location history..."
curl -s -X GET "$BASE_URL/api/tracking/history/KA01AB1234?limit=10" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | python3 -m json.tool
echo ""

# 6. Get active trips
echo "6️⃣  Getting active trips for vehicle..."
curl -s -X GET "$BASE_URL/api/tracking/trips/KA01AB1234?status=active" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | python3 -m json.tool
echo ""

# 7. Check Prometheus metrics
echo "7️⃣  Checking system metrics..."
curl -s "$BASE_URL/metrics" | grep -E "^(tracking_locations_total|http_requests_total)" | head -5
echo ""

echo "=================================================="
echo "✅ API Test Complete!"
echo ""
echo "📱 Next Steps:"
echo "   • Open http://localhost:8000/docs for interactive API docs"
echo "   • Run: python scripts/gps_simulator.py for GPS simulation"
echo "   • Check metrics at: http://localhost:8000/metrics"
echo ""
