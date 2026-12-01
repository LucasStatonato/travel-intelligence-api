from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalAPIError, LocationNotFoundError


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
        *,
        country_code: str | None = None,
    ) -> list[dict[str, Any]]:
        params = {
            "name": name,
            "count": count,
            "language": language,
            "format": "json",
        }
        if country_code is not None:
            params["countryCode"] = country_code.upper()

        data = await self._get_json("/search", params)
        results = data.get("results", [])
        if not isinstance(results, list) or not all(isinstance(item, dict) for item in results):
            raise ExternalAPIError("A API de localidades retornou dados inválidos.")
        return results

    async def get_location(self, location_id: int) -> dict[str, Any]:
        return await self._get_json(
            "/get",
            {"id": location_id, "language": "pt", "format": "json"},
            location_id=location_id,
        )

    async def _get_json(
        self, path: str, params: dict[str, str | int], *, location_id: int | None = None
    ) -> dict[str, Any]:
        try:
            async with httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
            ) as client:
                response = await client.get(
                    path,
                    params=params,
                )

                response.raise_for_status()

        except httpx.TimeoutException as exc:
            raise ExternalAPIError(
                "A API de localidades demorou muito para responder."
            ) from exc

        except httpx.HTTPStatusError as exc:
            if location_id is not None and exc.response.status_code in (400, 404):
                raise LocationNotFoundError(
                    f"Nenhuma localidade encontrada para o ID {location_id}."
                ) from exc
            raise ExternalAPIError(
                "A API de localidades retornou uma resposta inválida."
            ) from exc

        except httpx.RequestError as exc:
            raise ExternalAPIError(
                "Não foi possível conectar à API de localidades."
            ) from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise ExternalAPIError("A API de localidades retornou dados inválidos.") from exc
        if not isinstance(data, dict):
            raise ExternalAPIError("A API de localidades retornou dados inválidos.")
        return data
