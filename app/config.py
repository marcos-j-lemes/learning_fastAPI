# app/config.py
"""
Configuration settings for the application.
All hardcoded values should go here.
"""

class Settings:
    # App settings
    APP_NAME: str = "My Structured API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # CORS settings
    CORS_ORIGINS: list = [
        "http://localhost:8000",
        "http://localhost:5500",    # VS Code Live Server
        "http://127.0.0.1:5500",
        "http://localhost:3000",    # React default
        "*"                          # Allow all (only for development!)
    ]
    
    # API prefix (all routes start with /api/v1)
    API_PREFIX: str = "/api/v1"


# Create a global settings instance
settings = Settings()

