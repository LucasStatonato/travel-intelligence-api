from typing import Annotated

from fastapi import APIRouter, Query

from app.schemas.trip import TripAssessmentQuery, TripAssessmentResponse
from app.services.trip import TripService


router = APIRouter(prefix="/trips")


@router.get(
    "/assessment",
    response_model=TripAssessmentResponse,
    summary="Analisar a previsão para o período da viagem",
    description=(
        "Exibe a previsão disponível dentro das datas informadas e destaca os dias com menor "
        "probabilidade de precipitação. Datas passadas e fora do horizonte da previsão aparecem "
        "como períodos sem cobertura."
    ),
    responses={
        404: {"description": "Localidade inexistente"},
        503: {"description": "Open-Meteo indisponível"},
    },
)
async def assess_trip(query: Annotated[TripAssessmentQuery, Query()]) -> TripAssessmentResponse:
    return await TripService().assess(query.location_id, query.start_date, query.end_date)
