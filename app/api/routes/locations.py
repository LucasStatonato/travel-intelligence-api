from fastapi import APIRouter, Query, status

from app.schemas.location import LocationSearchResponse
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
    name: str = Query(
        min_length=2,
        max_length=100,
        examples=["Olímpia"],
        description="Nome da cidade ou localidade.",
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=20,
        description="Quantidade máxima de resultados.",
    ),
) -> LocationSearchResponse:
    service = LocationService()

    return await service.search(
        name=name.strip(),
        limit=limit,
    )
