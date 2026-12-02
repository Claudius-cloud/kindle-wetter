import math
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

RAIN = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82}
SNOW = {71, 73, 75, 77, 85, 86}
THUNDER = {95, 96, 99}
FOG = {45, 48}


# ---------- Symbole ----------
def lw(s):
    return max(2, s // 22)


def sun(dr, cx, cy, r, w):
    dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255, outline=0, width=w)
    for i in range(8):
        a = math.radians(i * 45)
        x1, y1 = cx + math.cos(a) * r * 1.35, cy + math.sin(a) * r * 1.35
        x2, y2 = cx + math.cos(a) * r * 1.75, cy + math.sin(a) * r * 1.75
        dr.line((x1, y1, x2, y2), fill=0, width=w)


def cloud(dr, x, y, s):
    w = lw(s)
    ellipses = [(0.05, 0.40, 0.40, 0.74), (0.22, 0.16, 0.62, 0.62),
                (0.45, 0.28, 0.80, 0.66), (0.62, 0.40, 0.96, 0.74)]
    rect = (0.23, 0.50, 0.78, 0.74)

    def box(b, g):
        return (x + b[0] * s - g, y + b[1] * s - g,
                x + b[2] * s + g, y + b[3] * s + g)

    # erst schwarze, vergrößerte Formen (Umriss), dann weiße Formen darüber
    for grow, color in ((w, 0), (0, 255)):
        for e in ellipses:
            dr.ellipse(box(e, grow), fill=color)
        dr.rectangle(box(rect, grow), fill=color)


def draw_icon(dr, code, x, y, s):
    w = lw(s)
    if code in (0, 1):
        sun(dr, x + s / 2, y + s / 2, 0.27 * s, w)
    elif code == 2:
        sun(dr, x + 0.32 * s, y + 0.30 * s, 0.15 * s, w)
        cloud(dr, x + 0.18 * s, y + 0.28 * s, 0.82 * s)
    elif code in FOG:
        for i, (x1, x2) in enumerate(((0.10, 0.90), (0.20, 0.80),
                                      (0.10, 0.90), (0.25, 0.75))):
            yy = y + (0.25 + 0.17 * i) * s
            dr.line((x + x1 * s, yy, x + x2 * s, yy), fill=0, width=w + 1)
    elif code in RAIN:
        cloud(dr, x, y, s)
        for fx in (0.28, 0.50, 0.72):
            dr.line((x + (fx + 0.05) * s, y + 0.80 * s,
                     x + (fx - 0.04) * s, y + 0.98 * s), fill=0, width=w)
    elif code in SNOW:
        cloud(dr, x, y, s)
        r = max(3, s * 0.04)
        for fx, fy in ((0.28, 0.86), (0.50, 0.94), (0.72, 0.86)):
            dr.ellipse((x + fx * s - r, y + fy * s - r,
                        x + fx * s + r, y + fy * s + r), fill=0)
    elif code in THUNDER:
        cloud(dr, x, y, s)
        pts = [(0.54, 0.50), (0.34, 0.80), (0.48, 0.80), (0.40, 1.00),
               (0.68, 0.68), (0.53, 0.68), (0.62, 0.50)]
        dr.polygon([(x + px * s, y + py * s) for px, py in pts], fill=0)
    else:  # 3 und alles Unbekannte: Wolke
        cloud(dr, x, y, s)


# ---------- Daten holen ----------
url = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}&timezone=Europe%2FBerlin"
    "&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m"
    "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum"
    "&forecast_days=4"
)
d = requests.get(url, timeout=30).json()
cur, day = d["current"], d["daily"]

# ---------- Bild zeichnen ----------
base = "/usr/share/fonts/truetype/dejavu/"
bold = lambda s: ImageFont.truetype(base + "DejaVuSans-Bold.ttf", s)
norm = lambda s: ImageFont.truetype(base + "DejaVuSans.ttf", s)

img = Image.new("L", (600, 800), 255)
dr = ImageDraw.Draw(img)

jetzt = datetime.now(ZoneInfo("Europe/Berlin"))
dr.text((30, 25), ORT, font=bold(44), fill=0)
dr.text((30, 80), f"{TAGE[jetzt.weekday()]}, {jetzt:%d.%m.%Y}", font=norm(28), fill=60)

dr.text((30, 135), f"{cur['temperature_2m']:.0f}°", font=bold(130), fill=0)
draw_icon(dr, cur["weather_code"], 400, 125, 170)

dr.text((30, 305), WMO.get(cur["weather_code"], "–"), font=bold(36), fill=0)
dr.text((30, 355),
        f"Gefühlt {cur['apparent_temperature']:.0f}°   Wind {cur['wind_speed_10m']:.0f} km/h",
        font=norm(26), fill=60)

dr.line((30, 415, 570, 415), fill=0, width=3)

y = 440
for i in range(4):
    dt = datetime.fromisoformat(day["time"][i])
    name = "Heute" if i == 0 else TAGE[dt.weekday()]
    draw_icon(dr, day["weather_code"][i], 30, y + 4, 56)
    dr.text((100, y), name, font=bold(30), fill=0)
    dr.text((220, y), WMO.get(day["weather_code"][i], "–"), font=norm(26), fill=0)
    dr.text((100, y + 38),
            f"{day['temperature_2m_min'][i]:.0f}° / {day['temperature_2m_max'][i]:.0f}°"
            f"    Regen {day['precipitation_sum'][i]:.1f} mm",
            font=norm(24), fill=60)
    y += 80

dr.text((30, 765), f"Stand {jetzt:%H:%M}", font=norm(20), fill=100)

img.save("weather.png")
