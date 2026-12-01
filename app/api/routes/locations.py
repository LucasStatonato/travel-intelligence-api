from typing import Annotated

from fastapi import APIRouter, Query, status

from app.schemas.location import LocationSearchQuery, LocationSearchResponse
from app.services.location import LocationService

router = APIRouter(prefix="/locations")


@router.get(
    "/search",
    response_model=LocationSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Pesquisar localidades",
    description=(
        "Pesquisa cidades e localidades pelo nome, retornando "
        "coordenadas e informações geográficas."
    ),
)
async def search_locations(
    query: Annotated[LocationSearchQuery, Query()],
) -> LocationSearchResponse:
    service = LocationService()

    return await service.search(
        name=query.name.strip(),
        limit=query.limit,
        country_code=query.country_code,
        state=query.state,
    )
