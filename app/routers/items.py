# app/routers/items.py
"""
Item endpoints.
This file ONLY handles HTTP request/response, NOT business logic.
"""
from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional

from ..schemas.item import (
    ItemCreate,      # INPUT: for creating
    ItemUpdate,      # INPUT: for updating
    ItemResponse,    # OUTPUT: single item
    ItemListResponse # OUTPUT: list of items
)
from ..schemas.common import MessageResponse
from ..services import item_service

router = APIRouter(prefix="/items", tags=["Items"])


# ============================================
# GET - No request body, only URL parameters
# ============================================
@router.get("/", response_model=ItemListResponse)
def get_items(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max items to return")
):
    """
    Get all items with pagination.
    
    Query parameters come from URL: /items/?skip=0&limit=10
    No request body needed for GET requests.
    """
    items = item_service.get_all_items(skip=skip, limit=limit)
    total = item_service.count_items()
    
    return ItemListResponse(
        items=items,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int):
    """Get a single item by ID"""
    item = item_service.get_item_by_id(item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    return item


# ============================================
# POST - Request body in JSON format
# ============================================
@router.post(
    "/", 
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new item",
    description="Creates a new item with the provided data"
)
def create_item(item: ItemCreate):
    """
    Create a new item.
    
    The request body must be JSON with this structure:
    ```json
    {
        "name": "required string",
        "description": "optional string",
        "price": 10.99,
        "category": "optional string",
        "tags": ["optional", "list"]
    }
    ```
    
    FastAPI automatically:
    1. Reads JSON from request body
    2. Validates against ItemCreate schema
    3. Returns 422 if validation fails
    """
    new_item = item_service.create_item(item)
    return new_item


# ============================================
# PUT - Request body for full/partial update
# ============================================
@router.put("/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: ItemUpdate):
    """
    Update an existing item.
    
    Only send fields you want to change:
    ```json
    {
        "price": 15.99
    }
    ```
    
    Fields not included will remain unchanged.
    """
    updated = item_service.update_item(item_id, item)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    return updated


# ============================================
# DELETE - No request body needed
# ============================================
@router.delete("/{item_id}", response_model=MessageResponse)
def delete_item(item_id: int):
    """Delete an item by ID"""
    deleted = item_service.delete_item(item_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    return MessageResponse(message=f"Item {item_id} deleted")