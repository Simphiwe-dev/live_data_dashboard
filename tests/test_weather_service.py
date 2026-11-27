"""Focused tests for parsing weather responses and reporting API failures."""

import unittest
from unittest.mock import Mock, patch

import requests

from weather_service import CITIES, WeatherServiceError, describe_weather, fetch_weather


def sample_payload() -> dict:
    """Return a small Open-Meteo-shaped response for service tests."""
    return {
        "current": {
            "temperature_2m": 22.4,
            "relative_humidity_2m": 53,
            "apparent_temperature": 23.1,
            "is_day": 1,
            "precipitation": 0.0,
            "weather_code": 1,
            "wind_speed_10m": 12.6,
        },
        "daily": {
            "time": ["2026-11-26", "2026-11-27"],
            "weather_code": [1, 3],
            "temperature_2m_max": [26.2, 24.0],
            "temperature_2m_min": [15.1, 14.0],
            "sunrise": ["2026-11-26T05:10", "2026-11-27T05:10"],
            "sunset": ["2026-11-26T18:35", "2026-11-27T18:35"],
        },
    }


class FetchWeatherTests(unittest.TestCase):
    @patch("weather_service.requests.get")
    def test_normalizes_current_conditions_and_forecast(self, get: Mock) -> None:
        response = Mock()
        response.json.return_value = sample_payload()
        get.return_value = response

        result = fetch_weather(CITIES["johannesburg"])

        self.assertEqual(result.city.name, "Johannesburg")
        self.assertEqual(result.current.temperature, 22.4)
        self.assertEqual(result.current.humidity, 53)
        self.assertEqual(result.forecast[0].high, 26.2)
        self.assertEqual(len(result.forecast), 2)
        get.assert_called_once()

    @patch("weather_service.requests.get")
    def test_reports_network_failure_with_friendly_message(self, get: Mock) -> None:
        get.side_effect = requests.ConnectionError("connection refused")

        with self.assertRaisesRegex(WeatherServiceError, "Check your internet connection"):
            fetch_weather(CITIES["johannesburg"])

    @patch("weather_service.requests.get")
    def test_rejects_incomplete_api_payload(self, get: Mock) -> None:
        response = Mock()
        response.json.return_value = {"current": {}, "daily": {}}
        get.return_value = response

        with self.assertRaisesRegex(WeatherServiceError, "incomplete data"):
            fetch_weather(CITIES["johannesburg"])

    def test_maps_wmo_codes_to_readable_conditions(self) -> None:
        self.assertEqual(describe_weather(0), "Clear sky")
        self.assertEqual(describe_weather(61), "Rain")
        self.assertEqual(describe_weather(95), "Thunderstorms")


if __name__ == "__main__":
    unittest.main()
