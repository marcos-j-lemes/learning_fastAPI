# app/services/item_service.py
"""
Item business logic.
This file ONLY handles data operations, NOT HTTP.
"""
from datetime import datetime
from typing import List, Optional
from ..schemas.item import ItemCreate, ItemUpdate, ItemResponse


# In-memory database (would be real DB in production)
_items_db: List[dict] = []
_id_counter = 0


def get_next_id() -> int:
    """Get next available ID"""
    global _id_counter
    _id_counter += 1
    return _id_counter


def create_item(data: ItemCreate) -> dict:
    """Create a new item in database"""
    new_item = {
        "id": get_next_id(),
        "name": data.name,
        "description": data.description,
        "price": data.price,
        "category": data.category,
        "tags": data.tags,
        "created_at": datetime.now()
    }
    _items_db.append(new_item)
    return new_item


def get_all_items(skip: int = 0, limit: int = 10) -> List[dict]:
    """Get all items with pagination"""
    return _items_db[skip : skip + limit]


def get_item_by_id(item_id: int) -> Optional[dict]:
    """Get single item by ID"""
    for item in _items_db:
        if item["id"] == item_id:
            return item
    return None


def update_item(item_id: int, data: ItemUpdate) -> Optional[dict]:
    """Update an existing item"""
    item = get_item_by_id(item_id)
    if not item:
        return None
    
    # Only update fields that were provided
    update_data = data.model_dump(exclude_unset=True)
    item.update(update_data)
    return item


def delete_item(item_id: int) -> Optional[dict]:
    """Delete an item"""
    for i, item in enumerate(_items_db):
        if item["id"] == item_id:
            return _items_db.pop(i)
    return None


def count_items() -> int:
    """Count total items"""
    return len(_items_db)