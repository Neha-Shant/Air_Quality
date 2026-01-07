# ⚠️ IMPORTANT: API Token Required

## Why All Cities Show the Same Data

Your app is currently using the **demo token** which only provides sample data. This is why all cities show identical information.

## ✅ Quick Fix (5 minutes)

### Step 1: Get Your FREE API Token
1. Visit: **https://aqicn.org/data-platform/token/**
2. Check "I agree with the Terms of Service"
3. Enter your email address
4. Enter your name
5. Click "Submit"
6. Check your email for the token (arrives instantly)

### Step 2: Add Your Token
1. Open the file: `frontend\.env`
2. Replace `demo` with your actual token:
   ```
   VITE_WAQI_TOKEN=your_actual_token_here
   ```
3. Save the file

### Step 3: Restart Frontend
1. In the PowerShell window running the frontend, press `Ctrl+C`
2. Run: `npm run dev`
3. Refresh your browser

## 🎉 Done!
Now each city will show real, unique air quality data!

---

## Notes
- The token is **completely FREE**
- You get **1,000 requests per second** (very generous!)
- The data cannot be sold or used in paid apps (per their terms)
- Attribution to World Air Quality Index is required

## Still Having Issues?
Check `API_TOKEN_FIX.md` for detailed troubleshooting.
