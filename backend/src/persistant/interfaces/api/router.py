"""Root API router composing feature routers."""

from fastapi import APIRouter

from persistant.interfaces.api import (
    auth,
    chat,
    dashboard,
    health,
    media,
    progress,
    settings,
    study_notes,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(media.router)
api_router.include_router(settings.router)
api_router.include_router(dashboard.router)
api_router.include_router(progress.router)
api_router.include_router(study_notes.router)
api_router.include_router(chat.router)
