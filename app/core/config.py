class Settings:
    PROJECT_NAME: str = "Travel Intelligence API"
    PROJECT_DESCRIPTION: str = (
        "API para consulta e análise inteligente de viagens."
    )
    VERSION: str = "0.5.0"
    API_V1_PREFIX: str = "/api/v1"

    OPEN_METEO_GEOCODING_URL: str = (
        "https://geocoding-api.open-meteo.com/v1"
    )

    OPEN_METEO_FORECAST_URL: str = (
        "https://api.open-meteo.com/v1"
    )

    EXTERNAL_API_TIMEOUT_SECONDS: float = 10.0


settings = Settings()
