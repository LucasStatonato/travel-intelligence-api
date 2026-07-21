from app.clients.open_meteo_geocoding import (
    OpenMeteoGeocodingClient,
)
from app.core.exceptions import LocationNotFoundError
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
    ) -> LocationSearchResponse:
        locations = await self.client.search_locations(
            name=name,
            count=limit,
        )

        if not locations:
            raise LocationNotFoundError(
                f"Nenhuma localidade encontrada para '{name}'."
            )

        results = [
            LocationResponse(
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
            for location in locations
        ]

        return LocationSearchResponse(
            query=name,
            total=len(results),
            results=results,
        )