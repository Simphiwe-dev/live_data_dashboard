"""Reusable Flet controls for the live weather dashboard."""

from datetime import datetime

import flet as ft

from weather_service import ForecastDay, WeatherData, describe_weather

BACKGROUND = "#F4F7FB"
SURFACE = "#FFFFFF"
INK = "#172B4D"
MUTED = "#718096"
ACCENT = "#3867E8"
GREEN = "#1E9B71"


def _panel(content: ft.Control, *, padding: int = 22) -> ft.Container:
    """Give dashboard sections a consistent card treatment."""
    return ft.Container(
        content=content,
        bgcolor=SURFACE,
        border=ft.Border.all(1, "#E8EDF5"),
        border_radius=18,
        padding=padding,
    )


def build_header() -> ft.Container:
    """Create the dashboard heading and live-status label."""
    return ft.Row(
        controls=[
            ft.Column(
                controls=[
                    ft.Text("WEATHER / LIVE CONDITIONS", size=11, weight=ft.FontWeight.BOLD, color=ACCENT),
                    ft.Text("Weather overview", size=28, weight=ft.FontWeight.BOLD, color=INK),
                    ft.Text("A clear view of what's happening outside.", size=14, color=MUTED),
                ],
                spacing=5,
                tight=True,
            ),
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(width=8, height=8, bgcolor=GREEN, border_radius=8),
                        ft.Text("LIVE DATA", size=11, weight=ft.FontWeight.BOLD, color=GREEN),
                    ],
                    spacing=8,
                    tight=True,
                ),
                bgcolor="#E9F7F1",
                border_radius=20,
                padding=ft.Padding.symmetric(horizontal=13, vertical=9),
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        wrap=True,
        run_spacing=14,
    )


def build_stat_card(label: str, value: str, detail: str, icon: ft.IconData) -> ft.Container:
    """Create one compact measurement card."""
    return _panel(
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(label.upper(), size=11, weight=ft.FontWeight.BOLD, color=MUTED),
                        ft.Icon(icon, size=19, color=ACCENT),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Text(value, size=25, weight=ft.FontWeight.BOLD, color=INK),
                ft.Text(detail, size=12, color=MUTED),
            ],
            spacing=10,
            tight=True,
        ),
        padding=18,
    )


def _weather_icon(code: int, *, is_day: bool = True) -> ft.IconData:
    """Choose a simple built-in icon for the WMO weather condition."""
    if code == 0 and is_day:
        return ft.Icons.WB_SUNNY_OUTLINED
    if code >= 51:
        return ft.Icons.WATER_DROP_OUTLINED
    return ft.Icons.CLOUD_OUTLINED


def build_current_card(data: WeatherData) -> ft.Container:
    """Show the selected city's current weather at a glance."""
    current = data.current
    return _panel(
        ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.LOCATION_ON_OUTLINED, color=ACCENT, size=18),
                                ft.Text(
                                    f"{data.city.name}, {data.city.country}",
                                    size=15,
                                    weight=ft.FontWeight.W_600,
                                    color=INK,
                                ),
                            ],
                            spacing=6,
                        ),
                        ft.Text(f"{current.temperature:.0f}°", size=68, weight=ft.FontWeight.W_700, color=INK),
                        ft.Text(describe_weather(current.weather_code), size=18, color=INK),
                        ft.Text(
                            f"Feels like {current.feels_like:.0f}°  ·  H: {data.forecast[0].high:.0f}°  L: {data.forecast[0].low:.0f}°",
                            size=13,
                            color=MUTED,
                        ),
                    ],
                    spacing=8,
                    tight=True,
                ),
                ft.Container(
                    content=ft.Icon(
                        _weather_icon(current.weather_code, is_day=current.is_day),
                        size=88,
                        color="#F1AC42" if current.weather_code == 0 else ACCENT,
                    ),
                    width=130,
                    height=130,
                    alignment=ft.Alignment(0, 0),
                    bgcolor="#F2F6FF",
                    border_radius=24,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            wrap=True,
            run_spacing=18,
        ),
        padding=26,
    )


def build_forecast_card(day: ForecastDay, *, is_today: bool = False) -> ft.Container:
    """Create one daily forecast tile."""
    return _panel(
        ft.Column(
            controls=[
                ft.Text(
                    "Today" if is_today else day.forecast_date.strftime("%a"),
                    size=13,
                    weight=ft.FontWeight.BOLD,
                    color=INK,
                ),
                ft.Icon(_weather_icon(day.weather_code), size=28, color=ACCENT),
                ft.Text(describe_weather(day.weather_code), size=11, color=MUTED),
                ft.Row(
                    controls=[
                        ft.Text(f"{day.high:.0f}°", size=14, weight=ft.FontWeight.BOLD, color=INK),
                        ft.Text(f"{day.low:.0f}°", size=14, color=MUTED),
                    ],
                    spacing=8,
                ),
                ft.Text(f"Sunrise {day.sunrise[-5:]}", size=10, color=MUTED),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=11,
            tight=True,
        ),
        padding=16,
    )


def build_dashboard_content(data: WeatherData) -> list[ft.Control]:
    """Assemble the current conditions, measurement cards, and forecast."""
    current = data.current
    forecast_tiles = [
        build_forecast_card(day, is_today=index == 0)
        for index, day in enumerate(data.forecast)
    ]

    return [
        build_current_card(data),
        ft.Row(
            controls=[
                build_stat_card(
                    "Feels like",
                    f"{current.feels_like:.0f}°",
                    "Perceived temperature",
                    ft.Icons.THERMOSTAT_OUTLINED,
                ),
                build_stat_card(
                    "Humidity",
                    f"{current.humidity}%",
                    "Relative humidity",
                    ft.Icons.WATER_DROP_OUTLINED,
                ),
                build_stat_card(
                    "Wind",
                    f"{current.wind_speed:.0f} km/h",
                    "At 10 metres",
                    ft.Icons.AIR,
                ),
                build_stat_card(
                    "Precipitation",
                    f"{current.precipitation:.1f} mm",
                    "Current conditions",
                    ft.Icons.WATER_OUTLINED,
                ),
            ],
            spacing=14,
            wrap=True,
            run_spacing=14,
        ),
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Five-day forecast", size=18, weight=ft.FontWeight.BOLD, color=INK),
                        ft.Text(
                            f"Updated {datetime.now().strftime('%H:%M')}",
                            size=12,
                            color=MUTED,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    wrap=True,
                ),
                ft.Row(controls=forecast_tiles, spacing=12, wrap=True, run_spacing=12),
            ],
            spacing=16,
        ),
    ]


def build_loading_state() -> ft.Container:
    """Show a compact loading state while the API request is in progress."""
    return _panel(
        ft.Row(
            controls=[
                ft.ProgressRing(width=22, height=22, stroke_width=2, color=ACCENT),
                ft.Text("Loading the latest conditions…", size=14, color=MUTED),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
        ),
        padding=30,
    )


def build_error_state(message: str) -> ft.Container:
    """Present a readable error instead of leaving a blank dashboard."""
    return _panel(
        ft.Column(
            controls=[
                ft.Icon(ft.Icons.CLOUD_OUTLINED, size=34, color="#D99030"),
                ft.Text("Weather data is unavailable", size=18, weight=ft.FontWeight.BOLD, color=INK),
                ft.Text(message, size=13, color=MUTED, text_align=ft.TextAlign.CENTER),
                ft.Text("Please try refreshing in a moment.", size=12, color=MUTED),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
        ),
        padding=32,
    )
