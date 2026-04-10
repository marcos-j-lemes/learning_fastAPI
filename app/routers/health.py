# app/routers/health.py
"""
Health check endpoints.
"""
from fastapi import APIRouter
from ..schemas.common import MessageResponse
from ..config import settings

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=MessageResponse)
def health_check():
    """Check if API is running"""
    return MessageResponse(message="API is healthy!")


@router.get("/info")
def app_info():
    """Get application information"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "debug": settings.DEBUG
    }