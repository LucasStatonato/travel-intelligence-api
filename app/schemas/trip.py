from datetime import date
from typing import Literal, Self

from pydantic import BaseModel, Field, model_validator

from app.schemas.location import LocationId, LocationResponse
from app.schemas.weather import DailyWeatherResponse


class TripPeriod(BaseModel):
    start_date: date = Field(description="Primeiro dia da viagem no fuso do destino.")
    end_date: date = Field(description="Último dia da viagem, incluído na consulta.")


class TripAssessmentQuery(TripPeriod):
    location_id: LocationId = Field(
        description="ID retornado pela busca de localidades.", examples=[3455923]
    )

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        if self.end_date < self.start_date:
            raise ValueError("A data final deve ser igual ou posterior à data inicial.")
        return self


class TripAssessmentResponse(TripPeriod):
    location: LocationResponse
    coverage: Literal["full", "partial", "none"]
    daily: list[DailyWeatherResponse]
    missing_periods: list[TripPeriod]
    best_days: list[date] = Field(
        description="Datas com a menor probabilidade máxima diária de precipitação."
    )
    ranking_criterion: Literal["lowest_daily_precipitation_probability"] = (
        "lowest_daily_precipitation_probability"
    )
