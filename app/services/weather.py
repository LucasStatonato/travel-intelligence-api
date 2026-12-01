from datetime import date, datetime
from typing import Any

from app.clients.open_meteo_weather import OpenMeteoWeatherClient
from app.core.exceptions import ExternalAPIError
from app.schemas.location import LocationResponse
from app.schemas.weather import (
    CurrentWeatherResponse,
    DailyWeatherResponse,
    WeatherLocationResponse,
    WeatherResponse,
)
from app.services.location import LocationService


class WeatherService:
    def __init__(
        self,
        location_service: LocationService | None = None,
        weather_client: OpenMeteoWeatherClient | None = None,
    ) -> None:
        self.location_service = location_service or LocationService()
        self.weather_client = weather_client or OpenMeteoWeatherClient()

    async def get_weather_by_city(
        self,
        city: str,
        forecast_days: int,
        *,
        country_code: str | None = None,
        state: str | None = None,
    ) -> WeatherResponse:
        location_search = await self.location_service.search(
            name=city,
            limit=1,
            country_code=country_code,
            state=state,
        )

        return await self._get_weather(location_search.results[0], forecast_days)

    async def get_weather_by_id(
        self, location_id: int, forecast_days: int
    ) -> WeatherResponse:
        location = await self.location_service.get_by_id(location_id)
        return await self._get_weather(location, forecast_days)

    async def get_daily_forecast(
        self, location: LocationResponse, forecast_days: int
    ) -> list[DailyWeatherResponse]:
        forecast = await self._get_forecast(location, forecast_days, include_current=False)
        return self._build_daily_forecast(forecast.get("daily"))

    async def _get_weather(
        self, location: LocationResponse, forecast_days: int
    ) -> WeatherResponse:
        forecast = await self._get_forecast(location, forecast_days)
        return self._build_response(location, forecast)

    async def _get_forecast(
        self, location: LocationResponse, forecast_days: int, *, include_current: bool = True
    ) -> dict[str, Any]:
        return await self.weather_client.get_forecast(
            latitude=location.latitude,
            longitude=location.longitude,
            timezone=location.timezone,
            forecast_days=forecast_days,
            include_current=include_current,
        )

    def _build_response(
        self,
        location: LocationResponse,
        forecast: dict[str, Any],
    ) -> WeatherResponse:
        current = forecast.get("current")
        daily = forecast.get("daily")

        if not current:
            raise ExternalAPIError(
                "A API meteorológica não retornou a previsão esperada."
            )

        daily_items = self._build_daily_forecast(daily)

        return WeatherResponse(
            location=WeatherLocationResponse(
                name=location.name,
                state=location.state,
                country=location.country,
                country_code=location.country_code,
                latitude=location.latitude,
                longitude=location.longitude,
                timezone=location.timezone,
            ),
            current=CurrentWeatherResponse(
                time=datetime.fromisoformat(current["time"]),
                temperature=current["temperature_2m"],
                apparent_temperature=current[
                    "apparent_temperature"
                ],
                relative_humidity=current[
                    "relative_humidity_2m"
                ],
                precipitation=current["precipitation"],
                weather_code=current["weather_code"],
                wind_speed=current["wind_speed_10m"],
            ),
            daily=daily_items,
        )

    def _build_daily_forecast(
        self,
        daily: Any,
    ) -> list[DailyWeatherResponse]:
        required_fields = [
            "time",
            "weather_code",
            "temperature_2m_min",
            "temperature_2m_max",
            "precipitation_probability_max",
            "precipitation_sum",
            "wind_speed_10m_max",
        ]

        if not isinstance(daily, dict) or not all(
            isinstance(daily.get(field), list) for field in required_fields
        ):
            raise ExternalAPIError(
                "A previsão diária retornou dados incompletos."
            )

        lengths = {
            len(daily[field])
            for field in required_fields
        }

        if len(lengths) != 1:
            raise ExternalAPIError(
                "A previsão diária retornou dados inconsistentes."
            )

        try:
            return [
                DailyWeatherResponse(
                    date=date.fromisoformat(day),
                    weather_code=daily["weather_code"][index],
                    minimum_temperature=daily["temperature_2m_min"][index],
                    maximum_temperature=daily["temperature_2m_max"][index],
                    precipitation_probability=daily["precipitation_probability_max"][index],
                    precipitation_sum=daily["precipitation_sum"][index],
                    wind_speed_max=daily["wind_speed_10m_max"][index],
                )
                for index, day in enumerate(daily["time"])
            ]
        except (TypeError, ValueError) as exc:
            raise ExternalAPIError("A previsão diária retornou dados inválidos.") from exc
