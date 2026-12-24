"""Current weather, from Open-Meteo (no API key needed)."""
import json
import queue
import threading
from urllib.parse import urlencode
from urllib.request import urlopen

from widget_util import BLUE, MUTED, Widget

# change these to use a different city
CITY = "Nagpur"
LATITUDE, LONGITUDE = 21.15, 79.09

API = "https://api.open-meteo.com/v1/forecast"

# the API sends a number, this turns it into words
CONDITIONS = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Rime fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    56: "Freezing drizzle", 57: "Freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    66: "Freezing rain", 67: "Freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light showers", 81: "Showers", 82: "Heavy showers",
    85: "Snow showers", 86: "Snow showers",
    95: "Thunderstorm", 96: "Thunderstorm, hail", 99: "Thunderstorm, hail",
}


def fetch_weather():
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        # no spaces after the commas, the API rejects them
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code",
        "timezone": "auto",
    }
    with urlopen(f"{API}?{urlencode(params)}", timeout=10) as response:
        return json.load(response)["current"]


def draw_weather(widget, data):
    condition = CONDITIONS.get(data["weather_code"], "Unknown")

    widget.text(120, 65, f"{data['temperature_2m']:.0f}°C", size=28)
    widget.text(120, 105, condition, BLUE, 11)
    widget.text(120, 130, f"Feels like {data['apparent_temperature']:.0f}°C", MUTED)
    widget.text(120, 152, f"Humidity {data['relative_humidity_2m']}%", MUTED)


def main():
    widget = Widget("Weather", height=175, top=462)
    widget.text(120, 25, CITY, MUTED, 10, tags="title")
    widget.text(120, 90, "Loading...", MUTED, 10, tags="status")

    results = queue.Queue()

    def download():  # runs in the background so the window doesn't freeze
        try:
            results.put(fetch_weather())
        except (OSError, ValueError, KeyError):  # no internet or a bad reply
            results.put(None)

    def update():
        threading.Thread(target=download, daemon=True).start()
        check()

    def check():  # only this side is allowed to touch the window
        try:
            data = results.get_nowait()
        except queue.Empty:
            widget.root.after(200, check)  # not here yet, look again soon
            return

        if data:
            widget.canvas.delete("live", "status")
            draw_weather(widget, data)
            widget.root.after(600_000, update)  # refresh every 10 minutes
        else:
            widget.canvas.itemconfig("status", text="Offline, retrying...")
            widget.root.after(60_000, update)

    update()
    widget.run()


if __name__ == "__main__":
    main()