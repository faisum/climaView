from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests
import pickle
import numpy as np
from pathlib import Path

# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass; .\.venv\Scripts\Activate.ps1
# uvicorn backend.main:app --reload --host 0.0.0.0 --port 8001
# http://127.0.0.1:8001/

# Create FastAPI app
app = FastAPI()

# Enable CORS so the frontend (served from a different port) can call this API
origins = [
    "http://127.0.0.1:8001",
    "http://localhost:8001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load ML model (path is computed relative to this file so it works regardless of working directory)
MODEL_PATH = Path(__file__).resolve().parent.parent / "model" / "weather_model.pkl"
model = pickle.load(open(MODEL_PATH, "rb"))

# Your OpenWeather API key
API_KEY = "4d2815ad285d14facc5580cdb84fb65c"


@app.get("/")
def home():
    return {"message": "ClimaView AI Weather API"}


@app.get("/live_weather")
def live_weather(city: str):

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url)
    data = response.json()

    humidity = data["main"]["humidity"]
    wind = data["wind"]["speed"]
    temp = data["main"]["temp"]

    prediction = model.predict(np.array([[humidity, wind]]))

    return {
        "city": city,
        "live_temperature": temp,
        "humidity": humidity,
        "wind_speed": wind,
        "AI_predicted_temperature": float(prediction[0])
    }