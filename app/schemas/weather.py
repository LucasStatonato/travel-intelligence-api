from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.location import LocationFilters


MAX_FORECAST_DAYS = 16


class WeatherQuery(LocationFilters):
    city: str = Field(
        min_length=2,
        max_length=100,
        examples=["Olímpia"],
        description="Nome da cidade pesquisada.",
    )
    forecast_days: int = Field(
        default=7,
        ge=1,
        le=MAX_FORECAST_DAYS,
        description="Quantidade de dias da previsão.",
    )


class CurrentWeatherResponse(BaseModel):
    time: datetime
    temperature: float
    apparent_temperature: float
    relative_humidity: int = Field(ge=0, le=100)
    precipitation: float = Field(ge=0)
    weather_code: int
    wind_speed: float = Field(ge=0)


class DailyWeatherResponse(BaseModel):
    date: date
    weather_code: int
    minimum_temperature: float
    maximum_temperature: float
    precipitation_probability: int = Field(ge=0, le=100)
    precipitation_sum: float = Field(ge=0)
    wind_speed_max: float = Field(ge=0)


class WeatherLocationResponse(BaseModel):
    name: str
    state: str | None = None
    country: str
    country_code: str
    latitude: float
    longitude: float
    timezone: str


class WeatherResponse(BaseModel):
    location: WeatherLocationResponse
    current: CurrentWeatherResponse
    daily: list[DailyWeatherResponse]
