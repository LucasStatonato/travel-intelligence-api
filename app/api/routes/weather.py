from fastapi import APIRouter, Query, status

from app.schemas.weather import WeatherResponse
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
    city: str = Query(
        min_length=2,
        max_length=100,
        examples=["Olímpia"],
        description="Nome da cidade pesquisada.",
    ),
    forecast_days: int = Query(
        default=7,
        ge=1,
        le=16,
        description="Quantidade de dias da previsão.",
    ),
) -> WeatherResponse:
    service = WeatherService()

    return await service.get_weather_by_city(
        city=city.strip(),
        forecast_days=forecast_days,
    )
