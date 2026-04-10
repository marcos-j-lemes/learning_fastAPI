# ============================================
# IMPORTS
# ============================================
from fastapi import FastAPI, HTTPException, Query, Path, status
from pydantic import BaseModel, Field
from typing import Optional, List

# ============================================
# APP CREATION
# ============================================
app = FastAPI(title="My API", version="1.0.0")

# ============================================
# PYDANTIC MODEL
# ============================================
class Item(BaseModel):
    name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    optional_field: Optional[str] = None

# ============================================
# PATH PARAMETER
# ============================================
@app.get("/items/{item_id}")  # REQUIRED in URL
def get_item(item_id: int):
    return {"id": item_id}

# ============================================
# QUERY PARAMETER
# ============================================
@app.get("/items/")  # Optional, after ?
def search(q: Optional[str] = None, limit: int = 10):
    return {"q": q, "limit": limit}

# ============================================
# REQUEST BODY (POST/PUT)
# ============================================
@app.post("/items/")
def create_item(item: Item):  # From JSON body
    return item

# ============================================
# RESPONSE MODEL
# ============================================
@app.get("/items/", response_model=List[Item])
def get_items():
    return [Item(name="test", price=10.0)]

# ============================================
# STATUS CODES
# ============================================
@app.post("/items/", status_code=201)
def create(item: Item):
    return item

# ============================================
# ERROR HANDLING
# ============================================
@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )
    return items[item_id]

# ============================================
# LIFESPAN EVENTS (Startup/Shutdown)
# ============================================
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting up...")
    ml_models.initialize_models()
    yield
    # Shutdown
    print("Shutting down...")

app = FastAPI(lifespan=lifespan)