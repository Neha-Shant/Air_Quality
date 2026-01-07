from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to MongoDB
MONGODB_URI = os.environ.get("MONGODB_URI")

if MONGODB_URI:
    try:
        client = MongoClient(MONGODB_URI)
        db = client['air_quality_db']
        
        print("\n" + "="*60)
        print("MONGODB DATA VIEWER")
        print("="*60)
        
        # Check AQI Readings Collection
        aqi_collection = db['aqi_readings']
        aqi_count = aqi_collection.count_documents({})
        print(f"\n📊 Total AQI Readings Stored: {aqi_count}")
        
        if aqi_count > 0:
            print("\n🌍 Recent AQI Readings:")
            print("-" * 60)
            for doc in aqi_collection.find().sort("timestamp", -1).limit(5):
                print(f"\nCity: {doc.get('city')}")
                print(f"Timestamp: {doc.get('timestamp')}")
                print(f"AQI: {doc.get('aqi')}")
                print(f"Pollutants: {doc.get('pollutants')}")
                print("-" * 60)
        
        # Check Predictions Collection
        predictions_collection = db['predictions']
        pred_count = predictions_collection.count_documents({})
        print(f"\n🔮 Total Predictions Stored: {pred_count}")
        
        if pred_count > 0:
            print("\n📈 Recent Predictions:")
            print("-" * 60)
            for doc in predictions_collection.find().sort("timestamp", -1).limit(5):
                print(f"\nCity: {doc.get('city')}")
                print(f"Timestamp: {doc.get('timestamp')}")
                print(f"Input Pollutants: {doc.get('input_pollutants')}")
                print(f"Predictions: {doc.get('predictions')}")
                print("-" * 60)
        
        # Get unique cities
        unique_cities = aqi_collection.distinct("city")
        print(f"\n🏙️  Cities Monitored: {unique_cities}")
        
        print("\n" + "="*60)
        print("✅ MongoDB Connection Successful!")
        print("="*60 + "\n")
        
        client.close()
        
    except Exception as e:
        print(f"❌ Error connecting to MongoDB: {e}")
else:
    print("❌ MONGODB_URI not found in .env file")
