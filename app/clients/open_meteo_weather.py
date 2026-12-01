from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalAPIError


class OpenMeteoWeatherClient:
    def __init__(
        self,
        base_url: str = settings.OPEN_METEO_FORECAST_URL,
        timeout: float = settings.EXTERNAL_API_TIMEOUT_SECONDS,
    ) -> None:
        self.base_url = base_url
        self.timeout = timeout

    async def get_forecast(
        self,
        latitude: float,
        longitude: float,
        timezone: str,
        forecast_days: int = 7,
        *,
        include_current: bool = True,
    ) -> dict[str, Any]:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "timezone": timezone,
            "forecast_days": forecast_days,
            "daily": ",".join(
                [
                    "weather_code",
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_probability_max",
                    "precipitation_sum",
                    "wind_speed_10m_max",
                ]
            ),
        }
        if include_current:
            params["current"] = ",".join(
                [
                    "temperature_2m",
                    "relative_humidity_2m",
                    "apparent_temperature",
                    "precipitation",
                    "weather_code",
                    "wind_speed_10m",
                ]
            )

        try:
            async with httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
            ) as client:
                response = await client.get(
                    "/forecast",
                    params=params,
                )

                response.raise_for_status()

        except httpx.TimeoutException as exc:
            raise ExternalAPIError(
                "A API meteorológica demorou muito para responder."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise ExternalAPIError(
                "A API meteorológica retornou uma resposta inválida."
            ) from exc

        except httpx.RequestError as exc:
            raise ExternalAPIError(
                "Não foi possível conectar à API meteorológica."
            ) from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise ExternalAPIError(
                "A API meteorológica retornou dados inválidos."
            ) from exc
        if not isinstance(data, dict):
            raise ExternalAPIError("A API meteorológica retornou dados inválidos.")
        return data
