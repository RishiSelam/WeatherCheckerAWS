import os
import joblib
import requests
import pandas as pd
import numpy as np
from dotenv import load_dotenv
import gradio as gr
from datetime import datetime, timedelta
from geopy.geocoders import Nominatim

load_dotenv()
OWM_KEY = os.getenv('OWM_API_KEY')
if not OWM_KEY:
    raise RuntimeError('Set OWM_API_KEY in environment or .env file')

GEOCODE_USER_AGENT = 'weather-forecast-app'

# OWM endpoints
GEOCODING_URL = 'http://api.openweathermap.org/geo/1.0/direct'
ONECALL_URL = 'https://api.openweathermap.org/data/2.5/onecall'

MODEL_PATH = os.getenv('MODEL_PATH', 'model.pkl')

# Load model
if os.path.exists(MODEL_PATH):
    mdl_blob = joblib.load(MODEL_PATH)
    MODEL = mdl_blob['model']
    LAGS = mdl_blob.get('lags', [1,2,3,6,12,24])
else:
    MODEL = None
    LAGS = [1,2,3,6,12,24]

def geocode_city(city):
    params = {'q': city, 'limit': 1, 'appid': OWM_KEY}
    r = requests.get(GEOCODING_URL, params=params, timeout=10)
    r.raise_for_status()
    res = r.json()
    if not res:
        raise ValueError('City not found')
    return res[0]['lat'], res[0]['lon']

def fetch_recent(lat, lon, hours=48):
    # Use the One Call 'hourly' forecast to get recent+forecasted hourly
    params = {'lat': lat, 'lon': lon, 'exclude': 'minutely,current,alerts', 'appid': OWM_KEY, 'units': 'metric'}
    r = requests.get(ONECALL_URL, params=params, timeout=15)
    r.raise_for_status()
    j = r.json()
    hourly = j.get('hourly', [])
    rows = []
    for hr in hourly[:hours]:
        rows.append({'dt': datetime.utcfromtimestamp(hr['dt']), 'temp': hr['temp']})
    df = pd.DataFrame(rows).sort_values('dt').reset_index(drop=True)
    return df, j.get('current', {})

def make_features_for_prediction(history_df, lags=LAGS):
    # history_df must be sorted ascending and include recent hours
    temps = history_df['temp'].tolist()
    features = {}
    for lag in lags:
        if lag <= len(temps):
            features[f'temp_lag_{lag}'] = temps[-lag]
    return pd.DataFrame([features])

def predict(city):
    lat, lon = geocode_city(city)
    df, current = fetch_recent(lat, lon, hours=48)
    if MODEL is None:
        return f"No trained model available. Current temperature: {current.get('temp','N/A')}°C"
    feats = make_features_for_prediction(df, LAGS)
    pred = MODEL.predict(feats)[0]
    return f"Predicted temperature for next hour in {city}: {pred:.2f}°C"

# Define Gradio interface
demo = gr.Interface(
    fn=predict,
    inputs=gr.Textbox(label="Enter City"),
    outputs=gr.Textbox(label="Predicted Temperature")
)

# Launch on EC2 public IP
if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.getenv("PORT", 7860)))
