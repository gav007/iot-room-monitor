import os
from dotenv import load_dotenv
import requests

def get_weather():
    # read the .env
    load_dotenv()

    API = os.getenv("OPENWEATHER_KEY")
    print(API)
    address = "https://api.openweathermap.org/data/2.5/weather?lat=53.350140&lon=-6.2662&units=metric&lang=en&appid="

    call = requests.get(address + API)

    data = call.json()

    temp = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    humidity = data["main"]["humidity"]
    pressure = data["main"]["pressure"]
    wind_speed = round(data["wind"]["speed"] * 3.6, 2)

    return temp, feels_like, humidity, pressure, wind_speed
