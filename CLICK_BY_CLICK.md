# 🎯 FIX YOUR 403 ERROR - Click-by-Click Guide

## ❌ Your Current Error:
```
403 Forbidden
"detail": "Not authenticated"
```

## ✅ The Fix (3 Simple Steps):

---

## **STEP 1: Login in Swagger UI**

**In your browser** (http://localhost:8000/docs):

1. Scroll down to find this section:
   ```
   Authentication
   └─ POST /api/auth/login
   ```

2. **Click** on `POST /api/auth/login` to expand it

3. **Click** the blue button: `Try it out`

4. You'll see two input boxes. Fill them:
   - **username**: `demodriver`
   - **password**: `DemoPass123!`

5. **Click** the big blue `Execute` button

6. **Look at the response** - you should see:
   ```json
   {
     "access_token": "eyJhbGc...",  ← This is your token!
     "token_type": "bearer",
     ...
   }
   ```

7. **SELECT and COPY** the entire `access_token` value (the long string)
   - It starts with `eyJ`
   - It's very long (200+ characters)
   - Triple-click to select all, then Cmd+C (Mac) or Ctrl+C (Windows)

---

## **STEP 2: Authorize in Swagger**

1. **Scroll to the very TOP** of the Swagger page

2. **Look for a green button** that says `Authorize` (with a padlock icon 🔓)
   - It's usually in the top-right area

3. **Click** the `Authorize` button

4. **A popup appears** titled "Available authorizations"

5. **In the text box** under "Value:", type:
   ```
   Bearer 
   ```
   (That's the word "Bearer" with a SPACE after it)

6. **Then paste your token** right after "Bearer "
   
   It should look like:
   ```
   Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJkZW1vZHJpdmVyIiw...
   ```

7. **Click** the `Authorize` button in the popup

8. **Click** `Close`

9. **✅ You're now authorized!** You should see closed padlocks (🔒) next to endpoints

---

## **STEP 3: Try Location Update Again**

1. **Scroll to** `POST /api/tracking/location`

2. **Click** to expand it

3. **Click** `Try it out`

4. **Replace the JSON** with this exact text:
   ```json
   {
     "vehicle_id": 1,
     "trip_id": 3,
     "latitude": 12.9716,
     "longitude": 77.5946,
     "speed": 45.0,
     "timestamp": "2026-02-22T13:30:00",
     "bearing": 90.0,
     "accuracy": 5.0
   }
   ```

5. **Click** `Execute`

6. **✅ SUCCESS!** You should now see:
   - Response code: `200` (not 403!)
   - Response body with `"status": "success"`

---

## 📸 Visual Reference:

```
┌──────────────────────────────────────────────────────┐
│  FastAPI - Swagger UI                                │
│                                                       │
│  [🔓 Authorize]  ← CLICK THIS!                       │
│                                                       │
│  ┌────────────────────────────────────────────────┐  │
│  │ Available authorizations                       │  │
│  │                                                │  │
│  │ HTTPBearer (http, Bearer)                      │  │
│  │                                                │  │
│  │ Value:                                         │  │
│  │ ┌──────────────────────────────────────────┐  │  │
│  │ │ Bearer eyJhbGciOiJIUzI1NiIsInR...        │  │  │
│  │ └──────────────────────────────────────────┘  │  │
│  │          ↑                                     │  │
│  │    Paste token here!                           │  │
│  │                                                │  │
│  │  [Authorize]  [Close]                          │  │
│  └────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────┘
```

---

## ⚠️ Common Mistakes:

| ❌ Wrong | ✅ Right |
|----------|----------|
| `eyJhbGc...` | `Bearer eyJhbGc...` |
| Forgot to click "Authorize" button | Clicked green "Authorize" button |
| Pasted token without "Bearer " | Added "Bearer " before token |
| Used wrong credentials | Used: demodriver / DemoPass123! |

---

## 🎯 Quick Checklist:

Before trying location update, make sure:
- [x] You logged in (POST /api/auth/login)
- [x] You copied the access_token
- [x] You clicked the green "Authorize" button
- [x] You pasted "Bearer TOKEN" (with the space!)
- [x] You clicked "Authorize" in the popup
- [x] You see closed padlocks next to endpoints

---

## 💡 Pro Tip:

The Swagger UI has **2 different buttons**:
1. **"Try it out"** button - enables editing the request
2. **"Authorize"** button (green, top right) - sets your token

You need BOTH! But the "Authorize" button is the key one you might have missed.

---

## 🆘 Still Not Working?

Try this in a **new terminal**:

```bash
cd ~/Documents/moveinsync-tracking-system
python3 get_token.py
```

This will:
- Login for you
- Display the token
- Test if it works
- Show you exactly what to paste in Swagger

---

## ✅ Success Looks Like:

After following these steps, when you try location update:

**Before (Your Error):**
```
Code: 403
"detail": "Not authenticated"
```

**After (Fixed!):**
```
Code: 200
{
  "status": "success",
  "message": "Location updated successfully",
  ...
}
```

---

## 🎓 Remember:

The **"Authorize" button** is separate from the endpoint's "Try it out" button!

Think of it like this:
1. **Authorize** = Unlock the doors (one time)
2. **Try it out** = Use a specific room (each endpoint)

You need to unlock the doors first! 🔐

---

**Need more help?** The token expires after 30 minutes. If it stops working later, just repeat Step 1 and Step 2 to get a fresh token!
