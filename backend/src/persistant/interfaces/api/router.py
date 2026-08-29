"""Root API router composing feature routers."""

from fastapi import APIRouter

from persistant.interfaces.api import health

api_router = APIRouter()
api_router.include_router(health.router)
