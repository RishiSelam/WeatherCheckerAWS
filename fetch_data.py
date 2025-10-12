import os
import requests
from dotenv import load_dotenv

load_dotenv()
OWM_KEY = os.getenv('OWM_API_KEY')
if not OWM_KEY:
    raise RuntimeError("Set OWM_API_KEY in environment or .env file")

GEOCODING_URL = "http://api.openweathermap.org/geo/1.0/direct"
CURRENT_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"

def geocode_city(city_name):
    params = {
        "q": city_name,
        "limit": 1,
        "appid": OWM_KEY
    }
    r = requests.get(GEOCODING_URL, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    if not data:
        raise ValueError("City not found")
    # pick first match
    return data[0]["lat"], data[0]["lon"]

def fetch_current_weather(city_name):
    lat, lon = geocode_city(city_name)
    params = {
        "lat": lat,
        "lon": lon,
        "appid": OWM_KEY,
        "units": "metric"
    }
    r = requests.get(CURRENT_WEATHER_URL, params=params, timeout=10)
    r.raise_for_status()
    return r.json()
