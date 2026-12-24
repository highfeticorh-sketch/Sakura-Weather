"""Weather data: standard library only, Open-Meteo for non-commercial use."""
import json
from urllib.parse import urlencode
from urllib.request import urlopen, Request

CITIES = {
    "东京": ("Tokyo", 35.6762, 139.6503),
    "大阪": ("Osaka", 34.6937, 135.5023),
    "京都": ("Kyoto", 35.0116, 135.7681),
}
API = "https://api.open-meteo.com/v1/forecast"

def condition(code, day=True):
    """Translate a WMO weather code into a Chinese label and icon type."""
    if code == 0:
        return ("晴朗" if day else "晴夜", "sun" if day else "moon")
    if code in (1, 2):
        return ("少云" if code == 1 else "多云", "partly")
    if code == 3:
        return "阴天", "cloud"
    if code in (45, 48):
        return "雾", "fog"
    if code in (51, 53, 55, 56, 57):
        return "毛毛雨", "rain"
    if code in (61, 63, 65, 66, 67, 80, 81, 82):
        return "降雨", "rain"
    if code in (71, 73, 75, 77, 85, 86):
        return "降雪", "snow"
    if code in (95, 96, 99):
        return "雷雨", "storm"
    return "未知天气", "cloud"

def build_url(city):
    _, lat, lon = CITIES[city]
    return API + "?" + urlencode({
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "hourly": "temperature_2m,weather_code,is_day",
        "timezone": "Asia/Tokyo", "forecast_days": 4,
        "temperature_unit": "celsius", "wind_speed_unit": "kmh",
    })

def parse_weather(payload):
    """Normalize provider JSON and reject incomplete data."""
    c, d, h = payload["current"], payload["daily"], payload["hourly"]
    now = c["time"]
    hourly = [
        (t, h["temperature_2m"][i], h["weather_code"][i], h["is_day"][i])
        for i, t in enumerate(h["time"]) if t >= now
    ][:6]
    days = list(zip(d["time"], d["temperature_2m_max"],
                    d["temperature_2m_min"], d["weather_code"]))[:3]
    if not days or not hourly:
        raise ValueError("天气预报数据不完整")
    out = {
        "time": now, "temperature": c["temperature_2m"],
        "humidity": c["relative_humidity_2m"], "feels_like": c["apparent_temperature"],
        "wind": c["wind_speed_10m"], "code": c["weather_code"],
        "day": bool(c["is_day"]), "hourly": hourly, "days": days,
    }
    for key in ("temperature", "humidity", "feels_like", "wind", "code"):
        if not isinstance(out[key], (int, float)):
            raise ValueError("当前天气数据不完整")
    return out

def get_weather(city):
    request = Request(build_url(city), headers={"User-Agent": "SakuraWeather/1.0"})
    with urlopen(request, timeout=12) as response:
        payload = json.load(response)
    return parse_weather(payload)
