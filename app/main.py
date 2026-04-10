# app/main.py
"""
Main application file.
ONLY handles: app creation, CORS, router inclusion.
NO business logic here!
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import health, items, users

# ============================================
# CREATE APP
# ============================================
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/docs",           # Swagger UI
    redoc_url="/redoc",         # ReDoc
)

# ============================================
# CORS CONFIGURATION
# ============================================
# CORS = Cross-Origin Resource Sharing
# Allows your frontend (different domain/port) to call your API
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,     # Which domains can call API
    allow_credentials=True,                  # Allow cookies
    allow_methods=["*"],                     # Allow all HTTP methods
    allow_headers=["*"],                     # Allow all headers
)

# ============================================
# INCLUDE ROUTERS
# ============================================
# All routes from routers will be prefixed with /api/v1
app.include_router(health.router, prefix=settings.API_PREFIX)
app.include_router(items.router, prefix=settings.API_PREFIX)
app.include_router(users.router, prefix=settings.API_PREFIX)


# ============================================
# SERVE STATIC FILES (Frontend)
# ============================================
from fastapi.staticfiles import StaticFiles
app.mount("/static", StaticFiles(directory="static"), name="static")