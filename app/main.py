from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import (
    ExternalAPIError,
    LocationNotFoundError,
)


def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.PROJECT_NAME,
        description=settings.PROJECT_DESCRIPTION,
        version=settings.VERSION,
    )

    application.include_router(
        api_router,
        prefix=settings.API_V1_PREFIX,
    )

    register_exception_handlers(application)

    return application


def register_exception_handlers(
    application: FastAPI,
) -> None:
    @application.exception_handler(LocationNotFoundError)
    async def location_not_found_handler(
        request: Request,
        exception: LocationNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "location_not_found",
                "message": str(exception),
                "path": request.url.path,
            },
        )

    @application.exception_handler(ExternalAPIError)
    async def external_api_error_handler(
        request: Request,
        exception: ExternalAPIError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "error": "external_api_unavailable",
                "message": str(exception),
                "path": request.url.path,
            },
        )


app = create_application()
