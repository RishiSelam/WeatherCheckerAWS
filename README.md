################################################################
# FILE: README.md
################################################################
"""
Weather Forecast — Minimal, practical pipeline using OpenWeatherMap, scikit-learn, and Gradio.
Designed for easy deployment on an AWS EC2 instance (or your local machine).


Contents (each is provided as a separate file in this repo):
- fetch_data.py # Fetch hourly historical weather (OpenWeatherMap)
- train.py # Build lag features, train RandomForestRegressor, save model.pkl
- gradio_app.py # Gradio UI: select city -> shows current weather + model forecast
- requirements.txt # Python dependencies
- .env.example # Example environment variables


Quickstart (local/EC2):
1. Install Python 3.9+ and create a venv
python -m venv venv
source venv/bin/activate
2. Copy .env.example to .env and set OWM_API_KEY
3. pip install -r requirements.txt
4. (Optional) Populate training data:
python fetch_data.py --lat 19.0760 --lon 72.8777 --hours 72 --out data/mumbai_72h.csv
python train.py --input data/mumbai_72h.csv --out model.pkl
5. Start the Gradio app (accessible at http://0.0.0.0:7860):
python gradio_app.py


EC2 notes:
- On EC2, open inbound security group for port 7860 (or use a reverse proxy / Nginx)
- Use systemd or pm2 to keep the app running, or create a Dockerfile and run a container


"""
# WeatherCheckerAWS (Light Version)

This version fetches **current weather** data only (no forecasting) to keep things lightweight and AWS-friendly.

## Setup

1. Copy `.env` & set your `OWM_API_KEY`.
2. Install dependencies:

   ```bash
   pip3 install -r requirements.txt
