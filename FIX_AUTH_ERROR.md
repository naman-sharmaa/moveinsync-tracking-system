# 🔐 FIXING "Not authenticated" Error - Step by Step

## ❌ Your Error:
```
403 Forbidden
"detail": "Not authenticated"
```

## ✅ Solution: You Need to Authorize!

---

## 🎯 **EXACT Steps to Fix (2 minutes):**

### **STEP 1: Login First**

In Swagger UI (http://localhost:8000/docs):

1. **Scroll down** to find: `POST /api/auth/login`
2. **Click** on it to expand
3. **Click** the blue "Try it out" button
4. **Fill in the form** (NOT JSON, use the form fields):
   - **username**: `demodriver`
   - **password**: `DemoPass123!`
   
   *(This user already exists in your database)*

5. **Click** "Execute"

6. **You should see response code 200** with something like:
   ```json
   {
     "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJkZW1vZHJpdmVyIiwiZXhwIjoxNzA5NDk5NjIzfQ...",
     "token_type": "bearer",
     ...
   }
   ```

7. **📋 COPY the entire access_token** (the long string starting with "eyJ...")
   - Click inside the token text
   - Select ALL of it (triple-click or Cmd+A)
   - Copy it (Cmd+C)

---

### **STEP 2: Authorize in Swagger**

1. **Scroll back to the TOP** of the Swagger page

2. **Look for the green "Authorize" button** (top right area, near the schemas)
   - It looks like a padlock icon with "Authorize" text

3. **Click "Authorize"**

4. **A popup window will appear** titled "Available authorizations"

5. **In the "Value" field**, type:
   ```
   Bearer YOUR_TOKEN_HERE
   ```
   
   **IMPORTANT**: 
   - Type the word `Bearer` (capital B)
   - Add a space
   - Then paste your token
   
   **Example**:
   ```
   Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJkZW1vZHJpdmVyIiwiZXhwIjoxNzA5NDk5NjIzfQ...
   ```

6. **Click** the "Authorize" button in the popup

7. **Click** "Close"

8. **✅ You should now see padlock icons** next to endpoints (they'll be closed/locked, meaning authorized)

---

### **STEP 3: Now Try Location Update Again**

1. **Find**: `POST /api/tracking/location`
2. **Click** "Try it out"
3. **Use this exact JSON** (copy-paste):
   ```json
   {
     "vehicle_id": 1,
     "trip_id": 3,
     "latitude": 12.9716,
     "longitude": 77.5946,
     "speed": 45.0,
     "timestamp": "2026-02-22T12:30:00",
     "bearing": 90.0,
     "accuracy": 5.0
   }
   ```

4. **Click** "Execute"

5. **✅ Should now work!** Response code should be **200** (not 403)

---

## 🎥 Visual Guide:

```
┌─────────────────────────────────────────┐
│  Swagger UI                             │
│  ┌───────────────────┐                  │
│  │   🔓 Authorize    │  ← Click here!   │
│  └───────────────────┘                  │
│                                         │
│  Available authorizations               │
│  ┌─────────────────────────────────┐   │
│  │ HTTPBearer (http, Bearer)       │   │
│  │                                 │   │
│  │ Value:                          │   │
│  │ Bearer eyJhbGc...  ← Paste here│   │
│  │                                 │   │
│  │  [Authorize] [Close]            │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

---

## 🔍 **Check if You're Authorized:**

After authorizing, you should see:
- **Padlock icons** (🔒) next to protected endpoints
- The padlock will be **closed** (authorized) not open (unauthorized)

---

## 📝 **Quick Test Script:**

Or use this terminal command to test directly:

```bash
cd ~/Documents/moveinsync-tracking-system

# Login and get token
TOKEN=$(curl -s -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demodriver&password=DemoPass123!" | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

echo "Token obtained: ${TOKEN:0:20}..."

# Test location update
curl -X POST "http://localhost:8000/api/tracking/location" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": 1,
    "trip_id": 3,
    "latitude": 12.9716,
    "longitude": 77.5946,
    "speed": 45.0,
    "timestamp": "2026-02-22T12:30:00",
    "bearing": 90.0,
    "accuracy": 5.0
  }'
```

---

## ⚠️ **Common Mistakes:**

1. **❌ Forgot "Bearer "** before the token
   - Wrong: `eyJhbGciOiJIUzI1NiIs...`
   - Right: `Bearer eyJhbGciOiJIUzI1NiIs...`

2. **❌ Copied token incorrectly** (missing characters)
   - Make sure you copy the ENTIRE token

3. **❌ Token expired** 
   - Tokens expire after 30 minutes
   - Just login again and get a new token

4. **❌ Wrong credentials**
   - Use existing user: `demodriver` / `DemoPass123!`
   - Or register a new user first

---

## ✅ **Success Looks Like:**

After authorization and execution, you should see:

```json
{
  "status": "success",
  "message": "Location updated successfully",
  "location_id": 1,
  "vehicle_id": 1,
  "timestamp": "2026-02-22T12:30:00"
}
```

**Response code**: 200 OK ✅ (not 403!)

---

## 🆘 **Still Not Working?**

1. **Refresh the Swagger page** and try again
2. **Make sure server is running**:
   ```bash
   # Check if server is running
   curl http://localhost:8000/health
   ```
3. **Try with a fresh user**:
   - Register new user first
   - Login with that user
   - Authorize
   - Try location update

---

## 🎯 **Remember:**

**Every time** you use a protected endpoint (like location update), you MUST:
1. ✅ Login first (get token)
2. ✅ Click "Authorize" button
3. ✅ Paste token with "Bearer " prefix
4. ✅ Then try your API call

The green "Authorize" button is your friend! 🔐

---

**Need more help?** Check [TESTING_GUIDE.md](TESTING_GUIDE.md) for detailed screenshots and explanations.
