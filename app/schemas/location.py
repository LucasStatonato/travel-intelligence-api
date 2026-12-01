from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


LocationId = Annotated[int, Field(ge=1, le=2_147_483_647)]


class LocationFilters(BaseModel):
    country_code: Annotated[
        str, StringConstraints(pattern=r"^[A-Za-z]{2}$")
    ] | None = Field(
        default=None,
        description="Código do país com duas letras (ISO 3166-1 alfa-2).",
        examples=["BR"],
    )
    state: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=100,
            pattern=r"^[^,]+$",
        ),
    ] | None = Field(
        default=None,
        description="Nome do estado ou da região administrativa equivalente.",
        examples=["São Paulo"],
    )


class LocationSearchQuery(LocationFilters):
    name: str = Field(
        min_length=2,
        max_length=100,
        examples=["Olímpia"],
        description="Nome da cidade ou localidade.",
    )
    limit: int = Field(
        default=10, ge=1, le=20, description="Quantidade máxima de resultados."
    )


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
