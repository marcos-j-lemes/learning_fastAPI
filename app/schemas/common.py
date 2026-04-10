# app/schemas/common.py
"""
Common schemas used across multiple routers.
"""
from pydantic import BaseModel
from typing import Optional


class MessageResponse(BaseModel):
    """Standard message response"""
    message: str
    success: bool = True


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: Optional[str] = None
    