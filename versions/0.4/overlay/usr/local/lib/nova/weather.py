import json
import threading
import urllib.parse
import urllib.request
from tools_common import Base, Gtk, GLib, button, row

CONDITIONS = {0:"Clear", 1:"Mostly clear", 2:"Partly cloudy", 3:"Overcast", 45:"Fog", 48:"Rime fog",
              51:"Light drizzle", 53:"Drizzle", 55:"Heavy drizzle", 61:"Light rain", 63:"Rain",
              65:"Heavy rain", 71:"Light snow", 73:"Snow", 75:"Heavy snow", 77:"Snow grains",
              80:"Rain showers", 81:"Rain showers", 82:"Heavy showers", 85:"Snow showers",
              86:"Heavy snow showers", 95:"Thunderstorm", 96:"Thunderstorm with hail", 99:"Thunderstorm with hail"}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent":"NovaDesktop/0.4"})
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.load(response)


class Window(Base):
    def __init__(self):
        super().__init__("Nova Weather", 550, 400)
        self.city = Gtk.Entry(placeholder_text="Enter city or town")
        self.city.connect("activate", self.search)
        self.box.pack_start(row(self.city, button("Forecast", self.search)), False, False, 0)
        self.result = Gtk.Label(label="Search for a city to see its forecast.")
        self.result.set_xalign(0)
        self.result.set_yalign(0)
        self.result.set_line_wrap(True)
        self.result.set_selectable(True)
        self.box.pack_start(self.result, True, True, 0)
        self.box.pack_start(Gtk.Label(label="Forecast data · Open-Meteo"), False, False, 0)
        self.busy = False
        self.closed = False
        self.connect("destroy", lambda _: setattr(self, "closed", True))

    def search(self, _):
        city = self.city.get_text().strip()
        if not city or self.busy:
            return
        self.busy = True
        self.result.set_text("Loading forecast…")
        def worker():
            try:
                query = urllib.parse.urlencode({"name":city, "count":1, "language":"en", "format":"json"})
                places = fetch("https://geocoding-api.open-meteo.com/v1/search?" + query).get("results", [])
                if not places:
                    raise ValueError("No matching city found.")
                place = places[0]
                query = urllib.parse.urlencode({"latitude":place["latitude"], "longitude":place["longitude"],
                    "current":"temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m",
                    "daily":"weather_code,temperature_2m_max,temperature_2m_min", "timezone":"auto", "forecast_days":5})
                data = fetch("https://api.open-meteo.com/v1/forecast?" + query)
                current, daily = data["current"], data["daily"]
                lines = [", ".join(str(place[k]) for k in ("name","admin1","country") if place.get(k)),
                    f"{current['temperature_2m']} °C · {CONDITIONS.get(current['weather_code'], 'Unknown')}",
                    f"Feels like {current['apparent_temperature']} °C · Humidity {current['relative_humidity_2m']}%",
                    f"Wind {current['wind_speed_10m']} km/h", "", "Five-day forecast"]
                for i, date in enumerate(daily["time"]):
                    lines.append(f"{date}    {daily['temperature_2m_min'][i]}–{daily['temperature_2m_max'][i]} °C    {CONDITIONS.get(daily['weather_code'][i], 'Unknown')}")
                message = "\n".join(lines)
            except Exception as error:
                message = "Forecast unavailable. Check your connection. " + str(error)
            GLib.idle_add(self.done, message)
        threading.Thread(target=worker, daemon=True).start()

    def done(self, message):
        if not self.closed:
            self.result.set_text(message)
            self.busy = False
        return False
