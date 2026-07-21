from fastapi import FastAPI

app = FastAPI(
    title="Travel Intelligence API",
    description="API para consulta e análise inteligente de viagens.",
    version="0.1.0",
)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "Travel Intelligence API está funcionando!",
        "version": "0.1.0",
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
    }
