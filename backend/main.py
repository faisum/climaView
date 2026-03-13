from fastapi import FastAPI
import requests
import pickle
import numpy as np

# Create FastAPI app
app = FastAPI()

# Load ML model
model = pickle.load(open("../model/weather_model.pkl", "rb"))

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