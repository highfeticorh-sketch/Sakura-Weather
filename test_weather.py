import unittest
from urllib.parse import urlparse, parse_qs
from unittest.mock import patch
import io
import json
from weather import build_url, condition, parse_weather, get_weather

FIXTURE = {
    "current": {"time":"2026-12-24T17:00","temperature_2m":10.5,
                "relative_humidity_2m":62,"apparent_temperature":8,
                "wind_speed_10m":12,"weather_code":61,"is_day":0},
    "hourly": {"time":[f"2026-12-24T{i:02}:00" for i in range(24)],
               "temperature_2m":[10]*24,"weather_code":[3]*24,"is_day":[0]*24},
    "daily":{"time":["2026-12-24","2026-12-25","2026-12-26"],
             "temperature_2m_max":[12,13,11],"temperature_2m_min":[6,7,5],
             "weather_code":[3,0,61]}
}

class WeatherTests(unittest.TestCase):
    def test_cities(self):
        for city in ("东京","大阪","京都"):
            q=parse_qs(urlparse(build_url(city)).query)
            self.assertEqual(q["timezone"],["Asia/Tokyo"])
            self.assertIn("relative_humidity_2m",q["current"][0])
        self.assertNotEqual(build_url("东京"),build_url("京都"))
    def test_conditions(self):
        self.assertEqual(condition(0,False),("晴夜","moon"))
        self.assertEqual(condition(61)[1],"rain")
        self.assertEqual(condition(95)[1],"storm")
    def test_parse(self):
        w=parse_weather(FIXTURE)
        self.assertEqual(w["temperature"],10.5)
        self.assertEqual(len(w["hourly"]),6)
        self.assertEqual(w["hourly"][0][0],"2026-12-24T17:00")
        self.assertEqual(len(w["days"]),3)
    def test_network_mock(self):
        with patch("weather.urlopen",return_value=io.BytesIO(json.dumps(FIXTURE).encode())):
            self.assertEqual(get_weather("东京")["humidity"],62)
    def test_invalid(self):
        with self.assertRaises(KeyError):
            parse_weather({})

if __name__ == "__main__":
    unittest.main()
