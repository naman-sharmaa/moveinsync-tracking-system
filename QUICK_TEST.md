# 🎯 QUICK START - Test in 5 Minutes!

Your browser should now be open to: **http://localhost:8000/docs**

## Database Status ✅
- **Users**: 2 registered (including demodriver)
- **Vehicles**: 1 (KA01MV1234)
- **Active Trips**: 3
- **Server**: Running on port 8000

---

## 🚀 5-Minute Testing Steps

### **STEP 1: Test Health (0:30)**
1. In Swagger UI, find `GET /health`
2. Click to expand → Click "Try it out" → Click "Execute"
3. ✅ Should see: `"status": "healthy"`

---

### **STEP 2: Register New User (1:00)**
1. Find `POST /api/auth/register`
2. Click "Try it out"
3. Use this data (copy-paste):
```json
{
  "username": "swagger_test_user",
  "email": "test@swagger.com",
  "password": "TestPass123!",
  "full_name": "Swagger Test User",
  "role": "driver"
}
```
4. Click "Execute"
5. ✅ Should see: Response code **201**

---

### **STEP 3: Login (1:30)**
1. Find `POST /api/auth/login`
2. Click "Try it out"
3. Fill form:
   - **username**: `swagger_test_user`
   - **password**: `TestPass123!`
4. Click "Execute"
5. ✅ **COPY the access_token** (you'll need it next!)

---

### **STEP 4: Authorize (2:00)**
1. Click green **"Authorize"** button (top right)
2. In the popup, paste your token:
   - Format: `Bearer YOUR_TOKEN`
   - Example: `Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
3. Click "Authorize" → Click "Close"
4. ✅ Padlock icons should appear next to endpoints

---

### **STEP 5: Get Your Profile (2:30)**
1. Find `GET /api/auth/me`
2. Click "Try it out" → "Execute"
3. ✅ Should see your user details

---

### **STEP 6: Send Location Update (4:00)**
1. Find `POST /api/tracking/location`
2. Click "Try it out"
3. Use this data:
```json
{
  "vehicle_id": 1,
  "trip_id": 3,
  "latitude": 12.9716,
  "longitude": 77.5946,
  "speed": 45.0,
  "timestamp": "2026-02-22T12:00:00",
  "bearing": 90.0,
  "accuracy": 5.0
}
```
4. Click "Execute"
5. ✅ Should see: `"status": "success"`

---

### **STEP 7: Check Location History (5:00)**
1. Find `GET /api/tracking/history/{vehicle_id}`
2. Click "Try it out"
3. Enter: `vehicle_id` = **1**
4. Click "Execute"
5. ✅ Should see array of locations

---

## 🎉 You're Done!

You've just tested:
- ✅ Health check
- ✅ User registration
- ✅ Authentication
- ✅ Authorization
- ✅ Protected endpoints
- ✅ Location tracking
- ✅ Data retrieval

---

## 📊 Additional Tests (Optional)

### Check Metrics
Open new tab: http://localhost:8000/metrics
You'll see Prometheus metrics showing all your requests!

### Check Root API
Open: http://localhost:8000/
Shows API information and available endpoints

---

## 🐛 Quick Troubleshooting

**❌ 401 Unauthorized?**
→ Click "Authorize" again and paste your token

**❌ 422 Validation Error?**
→ Check the request format matches the example exactly

**❌ Can't connect?**
→ Make sure server is running:
```bash
cd ~/Documents/moveinsync-tracking-system
source venv/bin/activate
uvicorn app.main:app --reload
```

---

## 📸 What to Show MoveInsync

1. **Screenshot** Swagger UI showing all green endpoints
2. **Screenshot** Successful location update (200 OK)
3. **Screenshot** Metrics page with request counts
4. **Screenshot** API docs showing 8+ endpoints

---

## ✅ Success Checklist

After 5 minutes, you should have:
- [x] Server health check passed
- [x] User created successfully
- [x] Login successful with token
- [x] Authorization working
- [x] Location update accepted
- [x] History retrieved
- [x] All tests returned 200/201 status

---

**🎓 For Complete Testing:**
See [TESTING_GUIDE.md](TESTING_GUIDE.md) for detailed step-by-step instructions.

**📚 For Architecture Details:**
See [DESIGN.md](DESIGN.md) for complexity analysis and design decisions.

**🚀 Ready for MoveInsync!**
