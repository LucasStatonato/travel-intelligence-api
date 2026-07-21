from fastapi import APIRouter

from app.api.routes import health, locations, root

api_router = APIRouter()

api_router.include_router(
    root.router,
    tags=["Application"],
)

api_router.include_router(
    health.router,
    tags=["Health"],
)

api_router.include_router(
    locations.router,
    tags=["Locations"],
)
