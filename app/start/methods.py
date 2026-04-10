from fastapi import FastAPI

app = FastAPI(
    title="My first API",
    description="Learning FastAPI",
    version="1.0.0"
)

@app.get("/")
def roor():
    """Root endpoint - return a welcome message"""
    return {"message":"Hello, World", "status": "success"}

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}

# ======================= 
# new topic about API with fastapi
# ======================

from typing import Optional

# Methods in FastAPI
# Simulated databases
fake_db = []

# GET - Read/Retrive data
@app.get("/item")
def get_all_item():
    return {"item": fake_db, "count": len(fake_db)}

@app.get("/item/{item_id}")
def get_item(item_id: int):
    """Get a specific item by ID"""
    for item in fake_db:
        if item["id"] == item_id:
            return item
    return {"error": "Item not found"}, 404

# ===============================
#  POST - Create new data
@app.get("/items")
def create_item(name: str, price: float):
    """Create a new item"""
    new_item = {
        "id": len(fake_db) + 1,
        "name": name,
        "price": price
    }
    fake_db.append(new_item)
    return {"message": "item created", "item": new_item}

# ============================================
# PUT - Update existing data
# ============================================
@app.put("/items/{item_id}")
def update_item(item_id: int, name: Optional[str] = None, price: Optional[float] = None):
    """Update an existing item"""
    for item in fake_db:
        if item["id"] == item_id:
            if name:
                item["name"] = name
            if price:
                item["price"] = price
            return {"message": "Item updated", "item": item}
    return {"error": "Item not found"}

# ============================================
# DELETE - Remove data
# ============================================
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    """Delete an item"""
    for i, item in enumerate(fake_db):
        if item["id"] == item_id:
            deleted = fake_db.pop(i)
            return {"message": "Item deleted", "item": deleted}
    return {"error": "Item not found"}



