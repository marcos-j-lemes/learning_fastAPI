# app/schemas/user.py
"""
All User-related Pydantic models.
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional


class UserCreate(BaseModel):
    """Schema for creating user - INPUT"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr  # Validates email format
    full_name: Optional[str] = Field(None, max_length=100)
    age: Optional[int] = Field(None, ge=18, le=120)
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "full_name": "John Doe",
                "age": 25
            }
        }


class UserResponse(BaseModel):
    """Schema for returning user - OUTPUT"""
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    age: Optional[int] = None