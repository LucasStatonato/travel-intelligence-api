from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get(
    "/",
    summary="Informações da aplicação",
    description="Retorna o nome, a versão e uma mensagem da API.",
)
def root() -> dict[str, str]:
    return {
        "message": "Travel Intelligence API está funcionando!",
        "application": settings.PROJECT_NAME,
        "version": settings.VERSION,
    }
