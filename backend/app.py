import requests
from flask import Flask, request, jsonify, make_response
import joblib
import numpy as np
import pandas as pd
import os
from tensorflow.keras.models import load_model
from flask_cors import CORS
from functools import wraps
from flask import current_app
from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# =======================
# CONFIGURATION
# =======================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# MongoDB Configuration
MONGODB_URI = os.environ.get("MONGODB_URI")
if MONGODB_URI:
    try:
        mongo_client = MongoClient(MONGODB_URI)
        db = mongo_client['air_quality_db']
        aqi_collection = db['aqi_readings']
        predictions_collection = db['predictions']
        print("✅ MongoDB Atlas connected successfully.")
    except Exception as e:
        print(f"❌ MongoDB connection error: {e}")
        mongo_client = None
        db = None
        aqi_collection = None
        predictions_collection = None
else:
    print("⚠️ MONGODB_URI not set. Running without database.")
    mongo_client = None
    db = None
    aqi_collection = None
    predictions_collection = None
DATA_FILE = os.path.join(BASE_DIR, "corrected_precautionary_data.csv")
MODEL_FILE = os.path.join(BASE_DIR, "pollution_cnn_lstm_model.h5")
SCALER_FILE = os.path.join(BASE_DIR, "pollution_scaler.pkl")
LABEL_ENCODER_FILE = os.path.join(BASE_DIR, "pollution_label_encoder.pkl")

app = Flask(__name__)

def add_cors_headers(response):
    # Allow requests from any origin during development
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    response.headers['Access-Control-Max-Age'] = '3600'
    return response

# CORS setup with permissive settings for development
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": False
    }
})

@app.after_request
def after_request(response):
    return add_cors_headers(response)

# Handle OPTIONS requests globally
@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        response = make_response()
        add_cors_headers(response)
        return response

@app.route('/')
def home():
    response = jsonify({"message": "Air Quality Monitoring API is running"})
    return response, 200

@app.route('/api/aqi', methods=['POST', 'OPTIONS'])
def save_aqi():
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'}), 200
        
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        # Log the received data for debugging
        print("Received AQI data:", data)
        
        # Send a proper response with the received data
        return jsonify({
            "message": "AQI data received successfully",
            "data": data
        }), 200
    except Exception as e:
        print("Error in /api/aqi endpoint:", str(e))
        return jsonify({"error": str(e)}), 400

# =======================
# LOAD MODEL & DATA
# =======================
try:
    model = load_model(MODEL_FILE)
    scaler = joblib.load(SCALER_FILE)
    label_encoder = joblib.load(LABEL_ENCODER_FILE)
    df = pd.read_csv(DATA_FILE)

    # Features that model & dataset share
    features = ["CO", "NO2", "PM2.5", "SO2"]

    print("✅ ML Model and preprocessors loaded successfully.")
except Exception as e:
    print(f"❌ Error loading model or preprocessors: {e}")
    model = None
    scaler = None
    label_encoder = None
    df = None


@app.route('/predict', methods=['POST', 'OPTIONS'])
def predict():
    if model is None or scaler is None or label_encoder is None or df is None:
        return jsonify({"error": "Model, preprocessors, or data not loaded."}), 500

    try:
        # =======================
        # STEP 1: Collect Inputs
        # =======================
        data = request.json
        
        co = float(data.get("CO", 0))
        no2 = float(data.get("NO2", 0))
        pm25 = float(data.get("PM2.5", 0))
        so2 = float(data.get("SO2", 0))
        city_name = data.get("city_name", "Unknown City")

        prediction_response = predict_logic(co, no2, pm25, so2, city_name)
        return jsonify(prediction_response), 200

    except Exception as e:
        # Return a general, but informative, error for the frontend
        return jsonify({"error": f"An unexpected error occurred during prediction: {str(e)}"}), 500



@app.route('/get_aqi_data', methods=['POST'])
def get_aqi_data():
    if request.method == 'OPTIONS':
        return jsonify({'message': 'OK'}), 200
    try:
        data = request.json
        city = data.get("city")
        if not city:
            return jsonify({"error": "City not provided"}), 400

        token = os.environ.get("WAQI_TOKEN")
        if not token:
            return jsonify({"error": "WAQI_TOKEN environment variable not set. Please get a token from https://aqicn.org/data-platform/token/"}), 500

        # Make request to WAQI API
        waqi_url = f"https://api.waqi.info/feed/{city}/?token={token}"
        
        try:
            waqi_response = requests.get(waqi_url, timeout=10)
            waqi_response.raise_for_status()  # Raise an exception for bad status codes
            waqi_data = waqi_response.json()
        except requests.exceptions.Timeout:
            return jsonify({"error": "Request to WAQI API timed out."}), 504
        except requests.exceptions.RequestException as e:
            return jsonify({"error": f"An error occurred with WAQI API: {e}"}), 500

        if waqi_data.get("status") != "ok":
            error_details = waqi_data.get("data", "No details provided")
            if error_details == "Invalid key":
                return jsonify({"error": "Invalid WAQI_TOKEN. Please get a new token from https://aqicn.org/data-platform/token/"}), 401
            return jsonify({"error": f"Failed to fetch data from WAQI API: {error_details}"}), 500

        # Extract pollutant data
        iaqi = waqi_data.get("data", {}).get("iaqi", {})
        co = iaqi.get("co", {}).get("v", 0)
        no2 = iaqi.get("no2", {}).get("v", 0)
        pm25 = iaqi.get("pm25", {}).get("v", 0)
        so2 = iaqi.get("so2", {}).get("v",0)

        # Store real-time AQI data in MongoDB
        if aqi_collection is not None:
            try:
                aqi_document = {
                    "city": city,
                    "timestamp": datetime.utcnow(),
                    "aqi": waqi_data.get("data", {}).get("aqi"),
                    "pollutants": {
                        "co": co,
                        "no2": no2,
                        "pm25": pm25,
                        "so2": so2
                    },
                    "location": {
                        "coordinates": waqi_data.get("data", {}).get("city", {}).get("geo", [])
                    },
                    "raw_data": waqi_data.get("data")
                }
                aqi_collection.insert_one(aqi_document)
                print(f"✅ Stored AQI data for {city} in MongoDB")
            except Exception as e:
                print(f"⚠️ Failed to store AQI data in MongoDB: {e}")

        # Call prediction logic
        prediction_response = predict_logic(co, no2, pm25, so2, city)

        # Combine responses
        response = {
            "waqi_data": waqi_data.get("data"),
            "prediction": prediction_response
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def predict_logic(co, no2, pm25, so2, city_name):
    if model is None or scaler is None or label_encoder is None or df is None:
        return {"error": "Model, preprocessors, or data not loaded."}

    try:
        # =======================
        # STEP 2: ML Prediction
        # =======================
        user_input = np.array([[co, no2, pm25, so2]])

        try:
            user_scaled = scaler.transform(user_input)
        except Exception as e:
            return {"error": f"Scaler transform failed: {str(e)}"}

        user_scaled = user_scaled.reshape((1, user_scaled.shape[1], 1))

        pred_source_idx = np.argmax(model.predict(user_scaled), axis=1)[0]
        pred_source = label_encoder.inverse_transform([pred_source_idx])[0]

        # =======================
        # STEP 3: Closest Row Lookup from Dataset
        # =======================
        try:
            closest_row = df.iloc[((df[features] - user_input) ** 2).sum(axis=1).idxmin()]
        except Exception as e:
            return {"error": f"Closest row lookup failed: {str(e)}"}

        pred_health = str(closest_row.get("health_impact", "N/A"))
        pred_measures = str(closest_row.get("Precautionary_Measures", "N/A"))

        try:
            pred_aqi = float(closest_row["AQI"])
        except Exception:
            pred_aqi = str(closest_row["AQI"])

        # =======================
        # STEP 4: Response
        # =======================
        response = {
            "source": pred_source,
            "health_impact": pred_health,
            "precautionary_measures": pred_measures,
            "aqi": pred_aqi,
            "city": city_name # Add city name to the response for front-end clarity
        }

        # Store prediction in MongoDB
        if predictions_collection is not None:
            try:
                prediction_document = {
                    "city": city_name,
                    "timestamp": datetime.utcnow(),
                    "input_pollutants": {
                        "co": float(co),
                        "no2": float(no2),
                        "pm25": float(pm25),
                        "so2": float(so2)
                    },
                    "predictions": response
                }
                predictions_collection.insert_one(prediction_document)
                print(f"✅ Stored prediction for {city_name} in MongoDB")
            except Exception as e:
                print(f"⚠️ Failed to store prediction in MongoDB: {e}")

        return response

    except Exception as e:
        # Return a general, but informative, error for the frontend
        return {"error": f"An unexpected error occurred during prediction: {str(e)}"}

# =======================
# MONGODB ENDPOINTS
# =======================

@app.route('/api/historical/<city>', methods=['GET'])
def get_historical_data(city):
    """Get historical AQI readings for a specific city"""
    if aqi_collection is None:
        return jsonify({"error": "Database not connected"}), 500
    
    try:
        # Get limit from query params (default 100)
        limit = int(request.args.get('limit', 100))
        
        # Fetch historical data sorted by timestamp descending
        historical_data = list(aqi_collection.find(
            {"city": city},
            {"_id": 0}  # Exclude MongoDB _id field
        ).sort("timestamp", -1).limit(limit))
        
        return jsonify({
            "city": city,
            "count": len(historical_data),
            "data": historical_data
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/predictions/<city>', methods=['GET'])
def get_predictions_history(city):
    """Get prediction history for a specific city"""
    if predictions_collection is None:
        return jsonify({"error": "Database not connected"}), 500
    
    try:
        limit = int(request.args.get('limit', 50))
        
        predictions = list(predictions_collection.find(
            {"city": city},
            {"_id": 0}
        ).sort("timestamp", -1).limit(limit))
        
        return jsonify({
            "city": city,
            "count": len(predictions),
            "data": predictions
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get overall statistics from the database"""
    if db is None:
        return jsonify({"error": "Database not connected"}), 500
    
    try:
        total_readings = aqi_collection.count_documents({})
        total_predictions = predictions_collection.count_documents({})
        
        # Get unique cities
        unique_cities = aqi_collection.distinct("city")
        
        return jsonify({
            "total_readings": total_readings,
            "total_predictions": total_predictions,
            "cities_monitored": len(unique_cities),
            "cities": unique_cities
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
