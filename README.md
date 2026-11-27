# Live Weather Dashboard

A lightweight desktop and web-ready weather dashboard built with **Python** and **Flet**. It fetches current conditions and a five-day forecast from the free [Open-Meteo API](https://open-meteo.com/) using `requests`—no API key required.

## Features

- Current temperature, apparent temperature, humidity, wind, and precipitation
- Five-day forecast with daily highs, lows, conditions, and sunrise times
- Six selectable cities across multiple time zones
- Refresh button and automatic refresh when changing locations
- Responsive dashboard layout with loading and friendly error states
- Non-blocking API requests so the interface remains responsive

## Requirements

- Python 3.10 or newer
- Internet access to reach Open-Meteo

## Setup

Create and activate a virtual environment, then install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

## Run

```bash
python main.py
```

Flet opens the application in its default view. Select a location to load its weather, or press **Refresh** to request the latest data.

## Project structure

```text
live_data_dashboard/
├── dashboard_ui.py             # Reusable dashboard components
├── main.py                     # Flet app layout and interaction handlers
├── requirements.txt            # Runtime dependencies
├── weather_service.py          # Open-Meteo client and response parsing
└── tests/
    └── test_weather_service.py # Weather service unit tests
```

## Tests

Run the focused service tests with:

```bash
python -m unittest discover -s tests -v
```

## Data source

Weather data is provided by [Open-Meteo](https://open-meteo.com/). The app requests the current temperature, humidity, apparent temperature, wind speed, precipitation, and WMO weather code, plus a five-day daily forecast. The selected city's time zone is sent to the API so forecast dates and sunrise times are local to that location.
