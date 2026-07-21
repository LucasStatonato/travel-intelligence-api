from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalAPIError


class OpenMeteoGeocodingClient:
    def __init__(
        self,
        base_url: str = settings.OPEN_METEO_GEOCODING_URL,
        timeout: float = settings.EXTERNAL_API_TIMEOUT_SECONDS,
    ) -> None:
        self.base_url = base_url
        self.timeout = timeout

    async def search_locations(
        self,
        name: str,
        count: int = 10,
        language: str = "pt",
    ) -> list[dict[str, Any]]:
        params = {
            "name": name,
            "count": count,
            "language": language,
            "format": "json",
        }

        try:
            async with httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
            ) as client:
                response = await client.get(
                    "/search",
                    params=params,
                )

                response.raise_for_status()

        except httpx.TimeoutException as exc:
            raise ExternalAPIError(
                "A API de localidades demorou muito para responder."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise ExternalAPIError(
                "A API de localidades retornou uma resposta inválida."
            ) from exc

        except httpx.RequestError as exc:
            raise ExternalAPIError(
                "Não foi possível conectar à API de localidades."
            ) from exc

        data = response.json()

        return data.get("results", [])
