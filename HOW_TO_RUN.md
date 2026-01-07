# 🚀 How to Run the Air Quality Monitoring System

## ⚡ Quick Start (Easiest Way)

**Just double-click this file:**
```
RESTART_APP.bat
```

That's it! Both servers will start automatically in separate windows.

---

## 📋 Manual Method (If needed)

### Step 1: Start Backend Server
Open PowerShell in project folder and run:
```powershell
cd backend
python app.py
```
**Wait for:** `✅ MongoDB Atlas connected successfully.` and `* Running on http://127.0.0.1:5000`

### Step 2: Start Frontend Server
Open a NEW PowerShell window and run:
```powershell
cd frontend
npm run dev
```
**Wait for:** `Local: http://localhost:5173/`

### Step 3: Open Application
Go to: **http://localhost:5173**

---

## 🌐 Access Points

- **Frontend (Main App):** http://localhost:5173
- **Backend API:** http://localhost:5000
- **MongoDB Atlas:** https://cloud.mongodb.com/

---

## 🛑 To Stop the Application

**Easy way:** Close the two PowerShell windows that opened

**Or in PowerShell:**
```powershell
# Stop all Python processes
Get-Process | Where-Object {$_.ProcessName -eq "python"} | Stop-Process -Force

# Stop all Node processes
Get-Process | Where-Object {$_.ProcessName -eq "node"} | Stop-Process -Force
```

---

## ✅ What's Pre-configured

- ✅ Python dependencies installed
- ✅ Node.js dependencies installed
- ✅ MongoDB Atlas connected
- ✅ WAQI API token configured
- ✅ ML model loaded

You don't need to install anything again!

---

## 🔍 Troubleshooting

### Backend won't start?
```powershell
# Make sure Python is in PATH
python --version

# If not found, run this first:
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
```

### Frontend won't start?
```powershell
cd frontend
npm install  # Only if you deleted node_modules
npm run dev
```

### Can't connect to MongoDB?
- Check your internet connection
- Verify MongoDB Atlas cluster is running
- Check backend/.env has correct MONGODB_URI

---

## 📊 View Stored Data

```powershell
cd backend
python view_mongodb_data.py
```

---

## 💾 Important Files (Don't Delete!)

- `backend/.env` - MongoDB connection & API token
- `frontend/.env` - API token
- `backend/pollution_cnn_lstm_model.h5` - ML model
- `backend/pollution_scaler.pkl` - Data scaler
- `backend/pollution_label_encoder.pkl` - Label encoder

---

## 🎯 Quick Commands Reference

```powershell
# Navigate to project
cd C:\Users\Neha\Desktop\AIR\Air-quality-monitoring-system-ai-ml

# Run everything (easiest)
.\RESTART_APP.bat

# View MongoDB data
cd backend
python view_mongodb_data.py

# Check backend status
curl http://localhost:5000

# Check frontend status
curl http://localhost:5173
```

---

**That's it! Just run `RESTART_APP.bat` and you're good to go!** 🚀
