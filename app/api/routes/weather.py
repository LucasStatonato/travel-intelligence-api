from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.schemas.location import LocationId
from app.schemas.weather import MAX_FORECAST_DAYS, WeatherQuery, WeatherResponse
from app.services.weather import WeatherService

router = APIRouter(prefix="/weather")


@router.get(
    "",
    response_model=WeatherResponse,
    status_code=status.HTTP_200_OK,
    summary="Consultar previsão do tempo",
    description=(
        "Pesquisa uma cidade e retorna as condições atuais "
        "e a previsão diária."
    ),
)
async def get_weather(
    query: Annotated[WeatherQuery, Query()],
) -> WeatherResponse:
    service = WeatherService()

    return await service.get_weather_by_city(
        city=query.city.strip(),
        forecast_days=query.forecast_days,
        country_code=query.country_code,
        state=query.state,
    )


@router.get(
    "/{location_id}",
    response_model=WeatherResponse,
    summary="Consultar previsão por ID da localidade",
    description="Use um ID retornado por `/api/v1/locations/search`.",
    responses={
        404: {"description": "Localidade inexistente"},
        503: {"description": "Open-Meteo indisponível"},
    },
)
async def get_weather_by_id(
    location_id: Annotated[LocationId, Path(examples=[3455923])],
    forecast_days: Annotated[int, Query(ge=1, le=MAX_FORECAST_DAYS)] = 7,
) -> WeatherResponse:
    return await WeatherService().get_weather_by_id(location_id, forecast_days)
