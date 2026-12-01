import unicodedata
from typing import Any

from pydantic import ValidationError

from app.clients.open_meteo_geocoding import (
    OpenMeteoGeocodingClient,
)
from app.core.exceptions import ExternalAPIError, LocationNotFoundError
from app.schemas.location import (
    LocationResponse,
    LocationSearchResponse,
)


class LocationService:
    def __init__(
        self,
        client: OpenMeteoGeocodingClient | None = None,
    ) -> None:
        self.client = client or OpenMeteoGeocodingClient()

    async def search(
        self,
        name: str,
        limit: int,
        *,
        country_code: str | None = None,
        state: str | None = None,
    ) -> LocationSearchResponse:
        search_name = name
        if state is not None:
            city_name = name.partition(",")[0].strip()
            search_name = f"{city_name}, {state}"

        locations = await self.client.search_locations(
            name=search_name,
            count=limit,
            country_code=country_code,
        )

        if state is not None:
            # O qualificador da Open-Meteo também aceita nomes de países.
            expected_state = self._normalize_state(state)
            locations = [
                location
                for location in locations
                if self._normalize_state(location.get("admin1") or "") == expected_state
            ]

        if not locations:
            raise LocationNotFoundError(
                f"Nenhuma localidade encontrada para '{name}'."
            )

        results = [self._build_location(location) for location in locations]
        return LocationSearchResponse(query=name, total=len(results), results=results)

    async def get_by_id(self, location_id: int) -> LocationResponse:
        location = self._build_location(await self.client.get_location(location_id))
        if location.id != location_id:
            raise ExternalAPIError("A API de localidades retornou um ID diferente do solicitado.")
        return location

    @staticmethod
    def _build_location(location: dict[str, Any]) -> LocationResponse:
        try:
            return LocationResponse(
                id=location["id"],
                name=location["name"],
                latitude=location["latitude"],
                longitude=location["longitude"],
                country=location.get("country", ""),
                country_code=location.get("country_code", ""),
                state=location.get("admin1"),
                timezone=location.get("timezone", "UTC"),
                population=location.get("population"),
            )
        except (KeyError, ValidationError) as exc:
            raise ExternalAPIError("A API de localidades retornou dados inválidos.") from exc

    @staticmethod
    def _normalize_state(state: str) -> str:
        decomposed = unicodedata.normalize("NFD", state.strip().casefold())
        return "".join(char for char in decomposed if not unicodedata.combining(char))
