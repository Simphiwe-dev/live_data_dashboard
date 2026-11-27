"""Launch the Flet live weather dashboard."""

import asyncio
import logging
from datetime import datetime

import flet as ft

from dashboard_ui import (
    ACCENT,
    BACKGROUND,
    MUTED,
    build_dashboard_content,
    build_error_state,
    build_header,
    build_loading_state,
)
from weather_service import CITIES, WeatherServiceError, fetch_weather

logger = logging.getLogger(__name__)


async def main(page: ft.Page) -> None:
    """Build the dashboard and connect the controls to the weather service."""
    page.title = "Weather Overview | Live Dashboard"
    page.bgcolor = BACKGROUND
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.min_width = 360
    page.window.min_height = 640

    city_picker = ft.Dropdown(
        label="Location",
        value="johannesburg",
        width=220,
        options=[
            ft.DropdownOption(key=key, text=f"{city.name}, {city.country}")
            for key, city in CITIES.items()
        ],
    )
    refresh_button = ft.FilledButton(
        content="Refresh",
        icon=ft.Icons.REFRESH_ROUNDED,
        on_click=None,
        bgcolor=ACCENT,
        color="#FFFFFF",
    )
    updated_label = ft.Text("Connecting to live weather…", size=12, color=MUTED)
    content = ft.Column(spacing=20, controls=[build_loading_state()])

    async def refresh_weather(_: ft.ControlEvent | None = None) -> None:
        """Fetch new data without blocking Flet's event loop."""
        refresh_button.disabled = True
        city_picker.disabled = True
        content.controls = [build_loading_state()]
        updated_label.value = "Fetching the latest conditions…"
        page.update()

        try:
            city = CITIES[city_picker.value or "johannesburg"]
            logger.info("Requesting weather for %s", city.name)
            # requests is synchronous; keep network latency off the UI event loop.
            weather = await asyncio.to_thread(fetch_weather, city)
            logger.info(
                "Weather data received for %s with %d forecast days",
                city.name,
                len(weather.forecast),
            )
        except WeatherServiceError as error:
            logger.warning("Weather request failed: %s", error)
            content.controls = [build_error_state(str(error))]
            updated_label.value = "Unable to update"
        else:
            dashboard_controls = build_dashboard_content(weather)
            logger.info("Built %d dashboard content controls", len(dashboard_controls))
            content.controls = dashboard_controls
            updated_label.value = f"Last updated {datetime.now().strftime('%H:%M:%S')}"
        finally:
            refresh_button.disabled = False
            city_picker.disabled = False
            page.update()

    async def on_city_change(_: ft.ControlEvent) -> None:
        await refresh_weather()

    city_picker.on_change = on_city_change
    refresh_button.on_click = refresh_weather

    page.add(
        ft.Container(
            content=ft.Column(
                controls=[
                    build_header(),
                    ft.Row(
                        controls=[
                            city_picker,
                            refresh_button,
                            ft.Container(content=updated_label, alignment=ft.Alignment(1, 0)),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        wrap=True,
                        run_spacing=10,
                    ),
                    content,
                    ft.Text("Weather data provided by Open-Meteo", size=11, color=MUTED),
                ],
                spacing=22,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.Padding.symmetric(horizontal=32, vertical=28),
            expand=True,
        )
    )

    await refresh_weather()


if __name__ == "__main__":
    ft.run(main)
