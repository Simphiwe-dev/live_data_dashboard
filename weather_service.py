"""Fetch and normalize current weather and forecast data from Open-Meteo."""

from dataclasses import dataclass
from datetime import date
import logging
from typing import Any

import requests

API_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT_SECONDS = 12
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class City:
    """A location supported by the dashboard."""

    name: str
    country: str
    latitude: float
    longitude: float
    timezone: str


@dataclass(frozen=True)
class CurrentConditions:
    """The current measurements returned by Open-Meteo."""

    temperature: float
    feels_like: float
    humidity: int
    wind_speed: float
    precipitation: float
    weather_code: int
    is_day: bool


@dataclass(frozen=True)
class ForecastDay:
    """A single day's high, low, and weather condition."""

    forecast_date: date
    high: float
    low: float
    weather_code: int
    sunrise: str
    sunset: str


@dataclass(frozen=True)
class WeatherData:
    """Normalized API data consumed by the dashboard UI."""

    city: City
    current: CurrentConditions
    forecast: list[ForecastDay]


class WeatherServiceError(Exception):
    """Raised when weather data cannot be retrieved or understood."""


CITIES = {
    "johannesburg": City("Johannesburg", "South Africa", -26.2041, 28.0473, "Africa/Johannesburg"),
    "cape_town": City("Cape Town", "South Africa", -33.9249, 18.4241, "Africa/Johannesburg"),
    "london": City("London", "United Kingdom", 51.5072, -0.1276, "Europe/London"),
    "new_york": City("New York", "United States", 40.7128, -74.0060, "America/New_York"),
    "tokyo": City("Tokyo", "Japan", 35.6762, 139.6503, "Asia/Tokyo"),
    "sydney": City("Sydney", "Australia", -33.8688, 151.2093, "Australia/Sydney"),
}

CURRENT_FIELDS = (
    "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,"
    "precipitation,weather_code,wind_speed_10m"
)
DAILY_FIELDS = "weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset"


def _number(data: dict[str, Any], key: str) -> float:
    """Return a numeric API field, rejecting missing or malformed values."""
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise WeatherServiceError("The weather service returned incomplete data.")
    return float(value)


def _list(data: dict[str, Any], key: str) -> list[Any]:
    """Return a list-valued API field or report an invalid response."""
    value = data.get(key)
    if not isinstance(value, list):
        raise WeatherServiceError("The weather service returned incomplete data.")
    return value


def fetch_weather(city: City) -> WeatherData:
    """Fetch current conditions and a five-day forecast for a location."""
    params = {
        "latitude": city.latitude,
        "longitude": city.longitude,
        "current": CURRENT_FIELDS,
        "daily": DAILY_FIELDS,
        "timezone": city.timezone,
        "forecast_days": 5,
    }

    try:
        response = requests.get(API_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        logger.info("Open-Meteo returned HTTP %d for %s", response.status_code, city.name)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as error:
        raise WeatherServiceError(
            "We couldn't reach the weather service. Check your internet connection and try again."
        ) from error
    except ValueError as error:
        raise WeatherServiceError(
            "The weather service sent an invalid response. Please try again."
        ) from error

    if not isinstance(payload, dict):
        raise WeatherServiceError("The weather service returned incomplete data.")
    current = payload.get("current")
    daily = payload.get("daily")
    if not isinstance(current, dict) or not isinstance(daily, dict):
        raise WeatherServiceError("The weather service returned incomplete data.")

    try:
        current_conditions = CurrentConditions(
            temperature=_number(current, "temperature_2m"),
            feels_like=_number(current, "apparent_temperature"),
            humidity=int(_number(current, "relative_humidity_2m")),
            wind_speed=_number(current, "wind_speed_10m"),
            precipitation=_number(current, "precipitation"),
            weather_code=int(_number(current, "weather_code")),
            is_day=bool(_number(current, "is_day")),
        )
        dates = _list(daily, "time")
        highs = _list(daily, "temperature_2m_max")
        lows = _list(daily, "temperature_2m_min")
        codes = _list(daily, "weather_code")
        sunrises = _list(daily, "sunrise")
        sunsets = _list(daily, "sunset")

        forecast: list[ForecastDay] = []
        # Open-Meteo's daily arrays share an index, so normalize each day together.
        for index, forecast_date in enumerate(dates[:5]):
            forecast.append(
                ForecastDay(
                    forecast_date=date.fromisoformat(str(forecast_date)),
                    high=float(highs[index]),
                    low=float(lows[index]),
                    weather_code=int(codes[index]),
                    sunrise=str(sunrises[index]),
                    sunset=str(sunsets[index]),
                )
            )
    except (IndexError, TypeError, ValueError) as error:
        raise WeatherServiceError("The weather service returned incomplete data.") from error

    if not forecast:
        raise WeatherServiceError("The weather service returned an empty forecast.")

    return WeatherData(city=city, current=current_conditions, forecast=forecast)


def describe_weather(code: int) -> str:
    """Convert a WMO weather code into a short, human-readable label."""
    if code == 0:
        return "Clear sky"
    if code in (1, 2):
        return "Mostly clear"
    if code == 3:
        return "Overcast"
    if code in (45, 48):
        return "Foggy"
    if 51 <= code <= 57:
        return "Drizzle"
    if 61 <= code <= 67 or 80 <= code <= 82:
        return "Rain"
    if 71 <= code <= 77 or code in (85, 86):
        return "Snow"
    if code in (95, 96, 99):
        return "Thunderstorms"
    return "Cloudy"
