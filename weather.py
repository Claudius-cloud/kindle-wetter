import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

LAT, LON, ORT = 49.49, 8.47, "Mannheim"

WMO = {
    0: "Klar", 1: "Überwiegend klar", 2: "Wolkig", 3: "Bedeckt",
    45: "Nebel", 48: "Reifnebel",
    51: "Leichter Niesel", 53: "Niesel", 55: "Starker Niesel",
    61: "Leichter Regen", 63: "Regen", 65: "Starker Regen",
    71: "Leichter Schnee", 73: "Schnee", 75: "Starker Schnee",
    80: "Leichte Schauer", 81: "Schauer", 82: "Starke Schauer",
    85: "Schneeschauer", 86: "Starke Schneeschauer",
    95: "Gewitter", 96: "Gewitter mit Hagel", 99: "Gewitter mit Hagel",
}
TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]

url = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}&timezone=Europe%2FBerlin"
    "&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m"
    "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum"
    "&forecast_days=4"
)
d = requests.get(url, timeout=30).json()
cur, day = d["current"], d["daily"]

base = "/usr/share/fonts/truetype/dejavu/"
bold = lambda s: ImageFont.truetype(base + "DejaVuSans-Bold.ttf", s)
norm = lambda s: ImageFont.truetype(base + "DejaVuSans.ttf", s)

img = Image.new("L", (600, 800), 255)
dr = ImageDraw.Draw(img)

jetzt = datetime.now(ZoneInfo("Europe/Berlin"))
dr.text((30, 25), ORT, font=bold(44), fill=0)
dr.text((30, 80), f"{TAGE[jetzt.weekday()]}, {jetzt:%d.%m.%Y}", font=norm(28), fill=60)

dr.text((30, 130), f"{cur['temperature_2m']:.0f}°", font=bold(150), fill=0)
dr.text((30, 305), WMO.get(cur["weather_code"], "–"), font=bold(36), fill=0)
dr.text((30, 355),
        f"Gefühlt {cur['apparent_temperature']:.0f}°   Wind {cur['wind_speed_10m']:.0f} km/h",
        font=norm(26), fill=60)

dr.line((30, 415, 570, 415), fill=0, width=3)

y = 440
for i in range(4):
    dt = datetime.fromisoformat(day["time"][i])
    name = "Heute" if i == 0 else TAGE[dt.weekday()]
    dr.text((30, y), name, font=bold(30), fill=0)
    dr.text((160, y), WMO.get(day["weather_code"][i], "–"), font=norm(26), fill=0)
    dr.text((30, y + 38),
            f"{day['temperature_2m_min'][i]:.0f}° / {day['temperature_2m_max'][i]:.0f}°"
            f"    Regen {day['precipitation_sum'][i]:.1f} mm",
            font=norm(24), fill=60)
    y += 80

dr.text((30, 765), f"Stand {jetzt:%H:%M}", font=norm(20), fill=100)

img.save("weather.png")
