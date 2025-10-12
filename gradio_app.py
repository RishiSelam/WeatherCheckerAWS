import os
from dotenv import load_dotenv
import gradio as gr
from fetch_data import fetch_current_weather

load_dotenv()
OWM_KEY = os.getenv("OWM_API_KEY")
if not OWM_KEY:
    raise RuntimeError("Set OWM_API_KEY in environment or .env file")

def get_weather(city):
    try:
        weather = fetch_current_weather(city)
    except Exception as e:
        return f"Error: {e}"
    # parse relevant fields
    main = weather.get("main", {})
    wind = weather.get("wind", {})
    weather_desc = weather.get("weather", [{}])[0].get("description", "")
    result = (
        f"Weather in {city}:\n"
        f"Temperature: {main.get('temp')} °C\n"
        f"Feels like: {main.get('feels_like')} °C\n"
        f"Humidity: {main.get('humidity')} %\n"
        f"Pressure: {main.get('pressure')} hPa\n"
        f"Wind speed: {wind.get('speed')} m/s\n"
        f"Description: {weather_desc}"
    )
    return result

with gr.Blocks() as demo:
    gr.Markdown("# Simple Weather Checker")
    city = gr.Textbox(label="City name (e.g., Pune, IN)")
    btn = gr.Button("Get Weather")
    output = gr.Textbox(label="Current weather data")
    btn.click(fn=get_weather, inputs=city, outputs=output)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.getenv("PORT", 7860)), share=True)
