from pydantic import BaseModel, Field


class LocationResponse(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    country: str
    country_code: str
    state: str | None = None
    timezone: str
    population: int | None = None


class LocationSearchResponse(BaseModel):
    query: str
    total: int = Field(ge=0)
    results: list[LocationResponse]
