import json
import math
import threading
import urllib.parse
import urllib.request
from tools_common import Base, Gtk, GLib, button, row

def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "NovaDesktop/1.0 (weather client)", **(headers or {})})
    with urllib.request.urlopen(req, timeout=15) as response:
        return json.load(response)

CONDITIONS = {0:"Clear",1:"Mostly clear",2:"Partly cloudy",3:"Overcast",45:"Fog",48:"Rime fog",51:"Light drizzle",53:"Drizzle",55:"Heavy drizzle",61:"Light rain",63:"Rain",65:"Heavy rain",71:"Light snow",73:"Snow",75:"Heavy snow",80:"Rain showers",81:"Rain showers",82:"Heavy showers",85:"Snow showers",86:"Heavy snow showers",95:"Thunderstorm",96:"Thunderstorm with hail",99:"Thunderstorm with hail"}

class Window(Base):
    def __init__(self):
        super().__init__("Nova Weather 1.0", 760, 620)
        self.place = None
        self.busy = False
        self.box.pack_start(row(Gtk.Label(label="City or town", xalign=0), self.city_entry()), False, False, 4)
        actions = Gtk.Box(spacing=8)
        refresh = button("Update forecast", self.search)
        radar = button("Live radar", self.open_radar)
        actions.pack_start(refresh, False, False, 0)
        actions.pack_start(radar, False, False, 0)
        self.box.pack_start(actions, False, False, 2)
        self.current = Gtk.Label(label="Enter a city for current weather, hourly and 7-day forecasts.", xalign=0)
        self.current.set_line_wrap(True)
        self.box.pack_start(self.current, False, False, 4)
        self.alert = Gtk.Label(label="Weather alerts appear here when available.", xalign=0)
        self.alert.set_line_wrap(True)
        self.box.pack_start(self.alert, False, False, 4)
        notebook = Gtk.Notebook()
        self.hourly = Gtk.Label(label="Hourly forecast", xalign=0, yalign=0)
        self.daily = Gtk.Label(label="7-day forecast", xalign=0, yalign=0)
        for label in (self.hourly, self.daily):
            label.set_selectable(True)
            scroll = Gtk.ScrolledWindow()
            scroll.add(label)
            notebook.append_page(scroll, Gtk.Label(label="Hourly" if label is self.hourly else "7 days"))
        self.box.pack_start(notebook, True, True, 0)
        self.box.pack_start(Gtk.Label(label="Forecast: Open-Meteo · Radar: RainViewer · Alerts: US National Weather Service", xalign=0), False, False, 2)
        self.connect("destroy", lambda *_: setattr(self, "closed", True))
        self.closed = False
        self.box.pack_start(Gtk.Label(label="Starting with your approximate internet location. You can change the city any time.", xalign=0), False, False, 0)
        GLib.idle_add(self.locate)

    def locate(self):
        def worker():
            try:
                place = get_json("https://ipapi.co/json/")
                city = place.get("city")
                if city:
                    GLib.idle_add(self.set_location, city)
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()
        return False

    def set_location(self, city):
        if not self.closed and not self.city.get_text():
            self.city.set_text(city)
            self.search()
        return False

    def city_entry(self):
        self.city = Gtk.Entry(placeholder_text="e.g. Seattle")
        self.city.connect("activate", self.search)
        return self.city

    def search(self, *_):
        city = self.city.get_text().strip()
        if not city or self.busy:
            return
        self.busy = True
        self.current.set_text("Loading current weather and forecasts…")
        def worker():
            try:
                q = urllib.parse.urlencode({"name": city, "count": 1, "language": "en", "format": "json"})
                places = get_json("https://geocoding-api.open-meteo.com/v1/search?" + q).get("results", [])
                if not places:
                    raise ValueError("No matching place found.")
                place = places[0]
                q = urllib.parse.urlencode({"latitude": place["latitude"], "longitude": place["longitude"],
                    "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m",
                    "hourly": "temperature_2m,precipitation_probability,weather_code",
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                    "temperature_unit": "fahrenheit", "wind_speed_unit": "mph", "timezone": "auto", "forecast_days": 7})
                data = get_json("https://api.open-meteo.com/v1/forecast?" + q)
                c, h, d = data["current"], data["hourly"], data["daily"]
                name = ", ".join(str(place[k]) for k in ("name", "admin1", "country") if place.get(k))
                now = f"{name}\n{c['temperature_2m']}°F · {CONDITIONS.get(c['weather_code'], 'Conditions')}\nFeels like {c['apparent_temperature']}°F · Humidity {c['relative_humidity_2m']}% · Wind {c['wind_speed_10m']} mph"
                hours = [f"{h['time'][i][11:16]}  {h['temperature_2m'][i]}°F  · {CONDITIONS.get(h['weather_code'][i], 'Conditions')} · rain chance {h['precipitation_probability'][i]}%" for i in range(min(24, len(h['time'])))]
                days = [f"{d['time'][i]}  {d['temperature_2m_min'][i]}–{d['temperature_2m_max'][i]}°F · {CONDITIONS.get(d['weather_code'][i], 'Conditions')} · rain chance {d['precipitation_probability_max'][i]}%" for i in range(len(d['time']))]
                alerts = "No active US alerts reported."
                try:
                    a = get_json(f"https://api.weather.gov/alerts/active?point={place['latitude']},{place['longitude']}", {"Accept": "application/geo+json"}).get("features", [])
                    alerts = "Active weather alerts: " + "; ".join(f["properties"].get("event", "Alert") + " — " + f["properties"].get("headline", "") for f in a[:4]) if a else "No active US alerts reported."
                except Exception:
                    alerts = "US weather alerts are temporarily unavailable. Outside the US, alert coverage may not be available."
                result = (now, "\n".join(hours), "\n".join(days), alerts, place)
            except Exception as error:
                result = ("Weather unavailable: " + str(error), "", "", "", None)
            GLib.idle_add(self.done, result)
        threading.Thread(target=worker, daemon=True).start()

    def done(self, result):
        if not self.closed:
            self.current.set_text(result[0]); self.hourly.set_text(result[1]); self.daily.set_text(result[2]); self.alert.set_text(result[3]); self.place = result[4]
        self.busy = False
        return False

    def open_radar(self, *_):
        if not self.place:
            self.search()
            self.current.set_text("Loading weather location. Click Live radar again when the forecast appears.")
            return
        Radar(self.place).show_all()

class Radar(Gtk.Window):
    def __init__(self, place):
        super().__init__(title="Nova Live Radar", default_width=700, default_height=560)
        self.place = place; self.zoom = 7; self.dx = 0; self.dy = 0; self.busy = False
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8); box.set_border_width(12); self.add(box)
        controls = Gtk.Box(spacing=6)
        for title, dx, dy, dz in [("←",-1,0,0),("→",1,0,0),("↑",0,-1,0),("↓",0,1,0),("−",0,0,-1),("+",0,0,1)]:
            b = Gtk.Button(label=title); b.connect("clicked", self.move, dx, dy, dz); controls.pack_start(b, False, False, 0)
        box.pack_start(controls, False, False, 0)
        self.image = Gtk.Image(); box.pack_start(self.image, True, True, 0)
        self.status = Gtk.Label(label="Loading radar…"); box.pack_start(self.status, False, False, 0)
        self.refresh()
    def move(self, _, dx, dy, dz):
        self.dx += dx; self.dy += dy; self.zoom = max(3, min(10, self.zoom + dz)); self.refresh()
    def refresh(self):
        if self.busy: return
        self.busy = True; self.status.set_text(f"RainViewer radar · zoom {self.zoom} · loading…")
        def worker():
            try:
                meta = get_json("https://api.rainviewer.com/public/weather-maps.json")
                frame = (meta.get("radar", {}).get("nowcast") or meta.get("radar", {}).get("past") or [])[-1]
                lat, lon = self.place["latitude"], self.place["longitude"]
                n = 2 ** self.zoom; x = int((lon + 180) / 360 * n); rad = math.radians(lat); y = int((1 - math.asinh(math.tan(rad)) / math.pi) / 2 * n)
                url = f"https://tilecache.rainviewer.com{frame['path']}/256/{self.zoom}/{x+self.dx}/{y+self.dy}/2/1_1.png"
                with urllib.request.urlopen(url, timeout=15) as response: raw = response.read()
                loader = GtkPixbuf(raw)
                GLib.idle_add(self.show_tile, loader.pixbuf, "RainViewer live radar tile")
            except Exception as error: GLib.idle_add(self.show_tile, None, "Radar unavailable: " + str(error))
        threading.Thread(target=worker, daemon=True).start()
    def show_tile(self, pixbuf, message):
        if pixbuf: self.image.set_from_pixbuf(pixbuf)
        self.status.set_text(message); self.busy = False; return False

class GtkPixbuf:
    def __init__(self, raw):
        from gi.repository import GdkPixbuf
        loader = GdkPixbuf.PixbufLoader.new(); loader.write(raw); loader.close(); self.pixbuf = loader.get_pixbuf()
