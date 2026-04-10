# app/schemas/item.py
"""
All Item-related Pydantic models.
Separate INPUT (create/update) from OUTPUT (response).
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ============================================
# INPUT SCHEMAS (What client sends to us)
# ============================================
class ItemCreate(BaseModel):
    """Schema for creating a new item - INPUT"""
    name: str = Field(
        ..., 
        min_length=1, 
        max_length=100,
        description="Name of the item"
    )
    description: Optional[str] = Field(
        None, 
        max_length=500,
        description="Optional description"
    )
    price: float = Field(
        ..., 
        gt=0, 
        le=999999.99,
        description="Price must be positive"
    )
    category: Optional[str] = Field(
        None,
        description="Item category"
    )
    tags: List[str] = Field(
        default_factory=list,
        description="List of tags"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Laptop",
                "description": "Gaming laptop",
                "price": 1299.99,
                "category": "electronics",
                "tags": ["gaming", "computer"]
            }
        }


class ItemUpdate(BaseModel):
    """Schema for updating an item - INPUT
    All fields are optional (only send what you want to change)
    """
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: Optional[float] = Field(None, gt=0, le=999999.99)
    category: Optional[str] = None
    tags: Optional[List[str]] = None


# ============================================
# OUTPUT SCHEMAS (What we send to client)
# ============================================
class ItemResponse(BaseModel):
    """Schema for returning item data - OUTPUT"""
    id: int
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None
    tags: List[str]
    created_at: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "Laptop",
                "description": "Gaming laptop",
                "price": 1299.99,
                "category": "electronics",
                "tags": ["gaming", "computer"],
                "created_at": "2024-01-15T10:30:00"
            }
        }


class ItemListResponse(BaseModel):
    """Schema for returning list of items"""
    items: List[ItemResponse]
    total: int
    skip: int
    limit: int