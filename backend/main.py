from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import requests
import pickle
import numpy as np
from pathlib import Path

# ---------------- APP SETUP ----------------
app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- LOAD MODELS ----------------
MODEL_DIR = Path(__file__).resolve().parent.parent / "model"

model_reg = pickle.load(open(MODEL_DIR / "weather_model.pkl", "rb"))
model_weather = pickle.load(open(MODEL_DIR / "model_weather.pkl", "rb"))
model_tempfeel = pickle.load(open(MODEL_DIR / "model_tempfeel.pkl", "rb"))

# ---------------- API KEY ----------------
API_KEY = "4d2815ad285d14facc5580cdb84fb65c"

# ---------------- HELPER FUNCTIONS ----------------
def rain_prediction(humidity):
    return "Rain" if humidity > 80 else "No Rain"

def wind_category(wind):
    if wind < 3:
        return "Low"
    elif wind < 7:
        return "Medium"
    else:
        return "High"

# ---------------- ROUTES ----------------
@app.get("/api/")
def home():
    return {"message": "ClimaView AI Weather API Running 🚀"}

@app.get("/api/live_weather")
def live_weather(city: str):

    try:
        # -------- FETCH WEATHER DATA --------
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        response = requests.get(url)
        data = response.json()

        if response.status_code != 200:
            return {"error": "City not found"}

        # -------- EXTRACT DATA --------
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind = data["wind"]["speed"]

        # Approximate extra features
        cloud = data["clouds"]["all"]
        precipitation = 0

        if "rain" in data:
            precipitation = data["rain"].get("1h", 0)

        # -------- ML PREDICTIONS --------

        # Prepare features for temperature prediction (including cloud cover)
        temp_features = np.array([[humidity, wind, cloud]])
        
        # Temperature prediction
        temp_pred = model_reg.predict(temp_features)[0]
        
        # Apply sanity check - if prediction is way off, use actual temperature
        # This prevents unrealistic predictions
        temp_diff = abs(temp_pred - temp)
        if temp_diff > 15:  # If difference > 15°C, use actual temp
            print(f"Warning: Temperature prediction {temp_pred}°C differs greatly from actual {temp}°C. Using actual temperature.")
            temp_pred = temp
        
        # Ensure it's a valid number
        temp_pred = float(temp_pred)
        if np.isnan(temp_pred) or np.isinf(temp_pred):
            temp_pred = temp

        # Classification prediction
        features = np.array([[temp, humidity, wind, cloud, precipitation]])

        weather_pred = str(model_weather.predict(features)[0]).strip()
        temp_feel_val = model_tempfeel.predict(features)[0]
        
        # Ensure temp_feel_pred is a valid float
        try:
            temp_feel_pred = float(temp_feel_val)
            if np.isnan(temp_feel_pred) or np.isinf(temp_feel_pred):
                temp_feel_pred = temp  # Fallback to actual temperature
        except:
            temp_feel_pred = temp

        # -------- EXTRA LOGIC --------
        rain_pred = rain_prediction(humidity)
        wind_cat = wind_category(wind)

        # -------- RESPONSE --------
        return {
            "city": city,
            "live_temperature": float(temp),
            "humidity": int(humidity),
            "wind_speed": float(wind),

            "weather_condition": weather_pred,
            "temp_feeling": float(temp_feel_pred),
            "rain_prediction": rain_pred,
            "wind_category": wind_cat,

            "AI_predicted_temperature": float(temp_pred)
        }

    except Exception as e:
        return {"error": str(e)}

# Mount static files LAST so API routes take priority
FRONTEND_PATH = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=str(FRONTEND_PATH), html=True), name="frontend")