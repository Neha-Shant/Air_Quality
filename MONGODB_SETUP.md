# MongoDB Atlas Integration Guide

## 🎯 Current Architecture (After Integration)

```
User → React.js Dashboard → Python Flask Backend → External API (WAQI)
                                    ↓
                              MongoDB Atlas
                                    ↓
                              ML Service (CNN+LSTM)
                                    ↓
                              Predictions
```

## ✅ What's Been Added

1. **MongoDB Integration**
   - Real-time AQI data storage
   - Historical readings tracking
   - ML predictions storage
   - Time-based queries support

2. **New API Endpoints**
   - `GET /api/historical/<city>?limit=100` - Get historical AQI readings
   - `GET /api/predictions/<city>?limit=50` - Get prediction history
   - `GET /api/stats` - Get overall statistics

3. **Data Models**
   - **AQI Readings Collection**: Stores real-time air quality data
   - **Predictions Collection**: Stores ML model predictions

## 🚀 Setup Steps

### Step 1: Create MongoDB Atlas Account (FREE)

1. Go to: **https://www.mongodb.com/cloud/atlas/register**
2. Sign up for a free account
3. Create a free M0 cluster (512MB storage - FREE forever)

### Step 2: Get Connection String

1. In MongoDB Atlas, click **"Connect"** on your cluster
2. Choose **"Connect your application"**
3. Copy the connection string (looks like):
   ```
   mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```
4. Replace `<username>` and `<password>` with your actual credentials

### Step 3: Configure Backend

1. Open: `backend\.env`
2. Replace `your_mongodb_atlas_uri_here` with your connection string:
   ```
   MONGODB_URI=mongodb+srv://myuser:mypass@cluster0.xxxxx.mongodb.net/air_quality_db?retryWrites=true&w=majority
   ```
3. Save the file

### Step 4: Install New Dependencies

```powershell
cd backend
python -m pip install pymongo dnspython python-dotenv
```

### Step 5: Restart Backend

Run the RESTART_APP.bat or manually restart the backend server.

## 📊 Database Structure

### Collection: `aqi_readings`
```json
{
  "city": "Delhi",
  "timestamp": "2026-01-07T...",
  "aqi": 150,
  "pollutants": {
    "co": 1.2,
    "no2": 45,
    "pm25": 75,
    "so2": 12
  },
  "location": {
    "coordinates": [28.7041, 77.1025]
  },
  "raw_data": {...}
}
```

### Collection: `predictions`
```json
{
  "city": "Delhi",
  "timestamp": "2026-01-07T...",
  "input_pollutants": {
    "co": 1.2,
    "no2": 45,
    "pm25": 75,
    "so2": 12
  },
  "predictions": {
    "source": "Vehicle Emissions",
    "health_impact": "Moderate",
    "precautionary_measures": "...",
    "aqi": 150
  }
}
```

## 🧪 Testing

### Test Historical Data Endpoint
```powershell
curl http://localhost:5000/api/historical/Delhi?limit=10
```

### Test Predictions History
```powershell
curl http://localhost:5000/api/predictions/Delhi?limit=5
```

### Test Statistics
```powershell
curl http://localhost:5000/api/stats
```

## 📝 Benefits

✅ **Data Persistence**: All AQI readings saved permanently
✅ **Historical Analysis**: Track air quality trends over time
✅ **ML Predictions Storage**: Keep record of all predictions
✅ **Time-based Queries**: Efficient date range queries
✅ **Scalable**: MongoDB Atlas handles millions of records
✅ **Analytics Ready**: Easy to generate reports and charts

## ⚠️ Note

The backend will run WITHOUT MongoDB if the connection string isn't set, but:
- No data will be stored
- Historical endpoints will return errors
- You'll see: "⚠️ MONGODB_URI not set. Running without database."

To enable full functionality, complete the MongoDB Atlas setup!
