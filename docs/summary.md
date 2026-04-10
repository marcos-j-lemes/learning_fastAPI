# FastAPI: Project Structure, Request Body, CORS & Frontend

## 📚 Table of Contents
1. Why Structure Matters
2. Professional Project Structure
3. Request Body Deep Dive
4. CORS Configuration
5. Building a Simple Frontend
6. Complete Working Example

---

## 1. Why Structure Matters

```
┌─────────────────────────────────────────────────────────────────┐
│                    ONE FILE vs STRUCTURED                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ❌ ONE FILE (main.py with 2000 lines)                          │
│  ├── Hard to find code                                         │
│  ├── Hard to test                                             │
│  ├── Multiple developers conflict                              │
│  ├── Can't reuse code                                         │
│                                                                 │
│  ✅ STRUCTURED PROJECT                                          │
│  ├── Each file has ONE responsibility                          │
│  ├── Easy to test (mock specific modules)                     │
│  ├── Team can work on different files                         │
│  ├── Code is reusable                                         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Professional Project Structure

```
my_project/
│
├── app/                          # Main application package
│   ├── __init__.py               # Makes it a Python package
│   │
│   ├── main.py                   # ⭐ ONLY: App creation, CORS, routers
│   │
│   ├── config.py                 # ⭐ ONLY: Configuration settings
│   │
│   ├── routers/                  # ⭐ ONLY: Route definitions (endpoints)
│   │   ├── __init__.py
│   │   ├── users.py              # All /users/* endpoints
│   │   ├── items.py              # All /items/* endpoints
│   │   └── health.py             # All /health/* endpoints
│   │
│   ├── schemas/                  # ⭐ ONLY: Pydantic models (Request/Response)
│   │   ├── __init__.py
│   │   ├── user.py               # User schemas
│   │   ├── item.py               # Item schemas
│   │   └── common.py             # Shared schemas
│   │
│   ├── services/                 # ⭐ ONLY: Business logic
│   │   ├── __init__.py
│   │   ├── user_service.py       # User business logic
│   │   └── item_service.py       # Item business logic
│   │
│   └── models/                   # ⭐ ONLY: Database models (if using DB)
│       ├── __init__.py
│       └── user.py
│
├── static/                       # Frontend files
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
├── tests/                        # Tests
│   ├── __init__.py
│   ├── test_users.py
│   └── test_items.py
│
├── requirements.txt
├── run.py                        # Entry point
└── .env                          # Environment variables
```

---

## 3. Building the Structured Project

### Step 1: Create Folder Structure

```bash
mkdir -p app/routers app/schemas app/services static/css static/js tests
touch app/__init__.py app/routers/__init__.py app/schemas/__init__.py app/services/__init__.py tests/__init__.py
```

---

### Step 2: Configuration (`app/config.py`)

```python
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
```

---

### Step 3: Schemas (`app/schemas/`)

#### `app/schemas/common.py` - Shared Schemas
```python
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
```

#### `app/schemas/item.py` - Item Schemas
```python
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
```

#### `app/schemas/user.py` - User Schemas
```python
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
```

---

### Step 4: Services (`app/services/`)

#### `app/services/item_service.py`
```python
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
```

#### `app/services/user_service.py`
```python
# app/services/user_service.py
"""
User business logic.
"""
from typing import List, Optional
from ..schemas.user import UserCreate, UserResponse


_users_db: List[dict] = []
_id_counter = 0


def get_next_id() -> int:
    global _id_counter
    _id_counter += 1
    return _id_counter


def create_user(data: UserCreate) -> dict:
    """Create a new user"""
    new_user = {
        "id": get_next_id(),
        "username": data.username,
        "email": data.email,
        "full_name": data.full_name,
        "age": data.age
    }
    _users_db.append(new_user)
    return new_user


def get_all_users() -> List[dict]:
    return _users_db


def get_user_by_id(user_id: int) -> Optional[dict]:
    for user in _users_db:
        if user["id"] == user_id:
            return user
    return None
```

---

### Step 5: Routers (`app/routers/`)

#### `app/routers/health.py`
```python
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
```

#### `app/routers/items.py` - WITH REQUEST BODY EXAMPLES
```python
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
```

#### `app/routers/users.py`
```python
# app/routers/users.py
"""
User endpoints.
"""
from fastapi import APIRouter, HTTPException, status
from ..schemas.user import UserCreate, UserResponse
from ..services import user_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
    """Create a new user"""
    new_user = user_service.create_user(user)
    return new_user


@router.get("/", response_model=list[UserResponse])
def get_users():
    """Get all users"""
    return user_service.get_all_users()


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    """Get user by ID"""
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    return user
```

---

### Step 6: Main Application (`app/main.py`)

```python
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
```

---

### Step 7: Entry Point (`run.py`)

```python
# run.py
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
```

---

### Step 8: Requirements

```
# requirements.txt
fastapi==0.109.0
uvicorn==0.27.0
pydantic[email]==2.5.3
```

---

## 4. Understanding CORS Deeply

```
┌─────────────────────────────────────────────────────────────────────┐
│                         WHAT IS CORS?                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Browser Security Rule:                                              │
│  "JavaScript on website A cannot make requests to website B"        │
│                                                                     │
│  Example:                                                           │
│  ┌─────────────────┐         ┌─────────────────┐                   │
│  │   Frontend      │         │     Backend     │                   │
│  │ localhost:5500  │ ───X─── │ localhost:8000  │                   │
│  │   (Browser)     │ BLOCKED │     (API)       │                   │
│  └─────────────────┘         └─────────────────┘                   │
│                                                                     │
│  Solution: Backend says "I allow localhost:5500" via CORS          │
│                                                                     │
│  ┌─────────────────┐         ┌─────────────────┐                   │
│  │   Frontend      │         │     Backend     │                   │
│  │ localhost:5500  │ ───✓─── │ localhost:8000  │                   │
│  │   (Browser)     │ ALLOWED │  (CORS enabled) │                   │
│  └─────────────────┘         └─────────────────┘                   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### CORS Options Explained:

```python
app.add_middleware(
    CORSMiddleware,
    
    # Which domains can access your API
    # ["*"] = allow everyone (DANGEROUS in production)
    # ["http://localhost:5500"] = only VS Code Live Server
    allow_origins=["http://localhost:5500", "http://localhost:3000"],
    
    # Allow sending cookies/authentication
    allow_credentials=True,
    
    # Which HTTP methods are allowed
    # ["*"] = all methods (GET, POST, PUT, DELETE, etc.)
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    
    # Which headers can be sent
    # ["*"] = all headers
    allow_headers=["*"],
)
```

---

## 5. Building the Frontend

### `static/index.html`
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FastAPI Frontend</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <div class="container">
        <h1>🛒 Item Manager</h1>
        
        <!-- Status Message -->
        <div id="status-message" class="hidden"></div>
        
        <!-- Create Item Form -->
        <div class="card">
            <h2>Create New Item</h2>
            <form id="create-form">
                <div class="form-group">
                    <label for="name">Name *</label>
                    <input type="text" id="name" required placeholder="Enter item name">
                </div>
                
                <div class="form-group">
                    <label for="description">Description</label>
                    <textarea id="description" placeholder="Optional description"></textarea>
                </div>
                
                <div class="form-group">
                    <label for="price">Price *</label>
                    <input type="number" id="price" required min="0.01" step="0.01" placeholder="0.00">
                </div>
                
                <div class="form-group">
                    <label for="category">Category</label>
                    <input type="text" id="category" placeholder="e.g., electronics">
                </div>
                
                <div class="form-group">
                    <label for="tags">Tags (comma separated)</label>
                    <input type="text" id="tags" placeholder="tag1, tag2, tag3">
                </div>
                
                <button type="submit" class="btn btn-primary">Create Item</button>
            </form>
        </div>
        
        <!-- Items List -->
        <div class="card">
            <h2>Items List</h2>
            <button onclick="loadItems()" class="btn btn-secondary">Refresh</button>
            <div id="items-list">
                <p class="empty">No items yet. Create one above!</p>
            </div>
        </div>
        
        <!-- Edit Modal -->
        <div id="edit-modal" class="modal hidden">
            <div class="modal-content">
                <h2>Edit Item</h2>
                <form id="edit-form">
                    <input type="hidden" id="edit-id">
                    <div class="form-group">
                        <label for="edit-name">Name</label>
                        <input type="text" id="edit-name" required>
                    </div>
                    <div class="form-group">
                        <label for="edit-description">Description</label>
                        <textarea id="edit-description"></textarea>
                    </div>
                    <div class="form-group">
                        <label for="edit-price">Price</label>
                        <input type="number" id="edit-price" required min="0.01" step="0.01">
                    </div>
                    <div class="form-group">
                        <label for="edit-category">Category</label>
                        <input type="text" id="edit-category">
                    </div>
                    <div class="modal-buttons">
                        <button type="submit" class="btn btn-primary">Save</button>
                        <button type="button" onclick="closeEditModal()" class="btn btn-secondary">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    </div>
    
    <script src="/static/js/app.js"></script>
</body>
</html>
```

### `static/css/style.css`
```css
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background-color: #f5f5f5;
    color: #333;
    line-height: 1.6;
}

.container {
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
}

h1 {
    text-align: center;
    margin-bottom: 30px;
    color: #2c3e50;
}

/* Cards */
.card {
    background: white;
    border-radius: 10px;
    padding: 25px;
    margin-bottom: 20px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.card h2 {
    margin-bottom: 20px;
    color: #34495e;
}

/* Forms */
.form-group {
    margin-bottom: 15px;
}

.form-group label {
    display: block;
    margin-bottom: 5px;
    font-weight: 600;
    color: #555;
}

.form-group input,
.form-group textarea {
    width: 100%;
    padding: 10px 15px;
    border: 2px solid #ddd;
    border-radius: 5px;
    font-size: 14px;
    transition: border-color 0.3s;
}

.form-group input:focus,
.form-group textarea:focus {
    outline: none;
    border-color: #3498db;
}

.form-group textarea {
    height: 80px;
    resize: vertical;
}

/* Buttons */
.btn {
    padding: 10px 20px;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    transition: all 0.3s;
    margin-right: 10px;
}

.btn-primary {
    background-color: #3498db;
    color: white;
}

.btn-primary:hover {
    background-color: #2980b9;
}

.btn-secondary {
    background-color: #95a5a6;
    color: white;
}

.btn-secondary:hover {
    background-color: #7f8c8d;
}

.btn-danger {
    background-color: #e74c3c;
    color: white;
}

.btn-danger:hover {
    background-color: #c0392b;
}

.btn-edit {
    background-color: #f39c12;
    color: white;
}

.btn-edit:hover {
    background-color: #e67e22;
}

/* Items List */
#items-list {
    margin-top: 15px;
}

.item-card {
    background: #f9f9f9;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 10px;
    border-left: 4px solid #3498db;
}

.item-card h3 {
    color: #2c3e50;
    margin-bottom: 5px;
}

.item-card .price {
    font-size: 18px;
    font-weight: bold;
    color: #27ae60;
}

.item-card .meta {
    color: #777;
    font-size: 13px;
    margin-top: 5px;
}

.item-card .tags {
    margin-top: 8px;
}

.item-card .tag {
    display: inline-block;
    background: #ecf0f1;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 12px;
    margin-right: 5px;
    color: #7f8c8d;
}

.item-card .actions {
    margin-top: 10px;
}

.empty {
    text-align: center;
    color: #999;
    padding: 20px;
}

/* Status Messages */
#status-message {
    padding: 12px 20px;
    border-radius: 5px;
    margin-bottom: 20px;
    font-weight: 500;
}

#status-message.success {
    background-color: #d4edda;
    color: #155724;
    border: 1px solid #c3e6cb;
}

#status-message.error {
    background-color: #f8d7da;
    color: #721c24;
    border: 1px solid #f5c6cb;
}

.hidden {
    display: none !important;
}

/* Modal */
.modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
}

.modal-content {
    background: white;
    padding: 30px;
    border-radius: 10px;
    width: 90%;
    max-width: 500px;
}

.modal-buttons {
    margin-top: 20px;
}
```

### `static/js/app.js`
```javascript
// ============================================
// CONFIGURATION
// ============================================
const API_BASE = "http://localhost:8000/api/v1";

// ============================================
// HELPER FUNCTIONS
// ============================================

/**
 * Show status message (success or error)
 */
function showMessage(message, type = "success") {
    const el = document.getElementById("status-message");
    el.textContent = message;
    el.className = type;
    el.classList.remove("hidden");
    
    // Auto-hide after 3 seconds
    setTimeout(() => {
        el.classList.add("hidden");
    }, 3000);
}

/**
 * Make API request with error handling
 */
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(API_BASE + url, {
            headers: {
                "Content-Type": "application/json",
            },
            ...options
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            // FastAPI returns error details in "detail"
            const errorMsg = data.detail || data.message || "Unknown error";
            throw new Error(errorMsg);
        }
        
        return data;
    } catch (error) {
        throw error;
    }
}

// ============================================
// CREATE ITEM
// ============================================
document.getElementById("create-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    
    // Get form values
    const name = document.getElementById("name").value;
    const description = document.getElementById("description").value || null;
    const price = parseFloat(document.getElementById("price").value);
    const category = document.getElementById("category").value || null;
    const tagsString = document.getElementById("tags").value;
    const tags = tagsString ? tagsString.split(",").map(t => t.trim()) : [];
    
    // Build request body (JSON)
    const body = {
        name,
        price,
        tags
    };
    
    // Only include optional fields if they have values
    if (description) body.description = description;
    if (category) body.category = category;
    
    try {
        // POST request with JSON body
        await apiRequest("/items/", {
            method: "POST",
            body: JSON.stringify(body)
        });
        
        showMessage("Item created successfully! ✅");
        document.getElementById("create-form").reset();
        loadItems();
    } catch (error) {
        showMessage("Error: " + error.message, "error");
    }
});

// ============================================
// LOAD ITEMS
// ============================================
async function loadItems() {
    const container = document.getElementById("items-list");
    container.innerHTML = "<p>Loading...</p>";
    
    try {
        // GET request - no body needed
        const data = await apiRequest("/items/?skip=0&limit=100");
        
        if (data.items.length === 0) {
            container.innerHTML = "<p class='empty'>No items yet. Create one above!</p>";
            return;
        }
        
        container.innerHTML = data.items.map(item => `
            <div class="item-card">
                <h3>${item.name}</h3>
                <div class="price">$${item.price.toFixed(2)}</div>
                ${item.description ? `<p>${item.description}</p>` : ""}
                ${item.category ? `<div class="meta">Category: ${item.category}</div>` : ""}
                ${item.tags.length > 0 ? `
                    <div class="tags">
                        ${item.tags.map(tag => `<span class="tag">${tag}</span>`).join("")}
                    </div>
                ` : ""}
                <div class="meta">ID: ${item.id} | Created: ${new Date(item.created_at).toLocaleString()}</div>
                <div class="actions">
                    <button class="btn btn-edit" onclick="openEditModal(${item.id})">Edit</button>
                    <button class="btn btn-danger" onclick="deleteItem(${item.id})">Delete</button>
                </div>
            </div>
        `).join("");
        
    } catch (error) {
        container.innerHTML = `<p class="error">Error loading items: ${error.message}</p>`;
    }
}

// ============================================
// DELETE ITEM
// ============================================
async function deleteItem(id) {
    if (!confirm("Are you sure you want to delete this item?")) {
        return;
    }
    
    try {
        await apiRequest(`/items/${id}`, {
            method: "DELETE"
        });
        
        showMessage("Item deleted! 🗑️");
        loadItems();
    } catch (error) {
        showMessage("Error: " + error.message, "error");
    }
}

// ============================================
// EDIT ITEM
// ============================================
let currentEditId = null;

function openEditModal(id) {
    currentEditId = id;
    document.getElementById("edit-modal").classList.remove("hidden");
    
    // Fetch current item data
    apiRequest(`/items/${id}`).then(item => {
        document.getElementById("edit-id").value = item.id;
        document.getElementById("edit-name").value = item.name;
        document.getElementById("edit-description").value = item.description || "";
        document.getElementById("edit-price").value = item.price;
        document.getElementById("edit-category").value = item.category || "";
    }).catch(error => {
        showMessage("Error: " + error.message, "error");
        closeEditModal();
    });
}

function closeEditModal() {
    document.getElementById("edit-modal").classList.add("hidden");
    currentEditId = null;
}

document.getElementById("edit-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const body = {
        name: document.getElementById("edit-name").value,
        price: parseFloat(document.getElementById("edit-price").value),
        description: document.getElementById("edit-description").value || null,
        category: document.getElementById("edit-category").value || null
    };
    
    try {
        // PUT request with JSON body
        await apiRequest(`/items/${currentEditId}`, {
            method: "PUT",
            body: JSON.stringify(body)
        });
        
        showMessage("Item updated! ✏️");
        closeEditModal();
        loadItems();
    } catch (error) {
        showMessage("Error: " + error.message, "error");
    }
});

// ============================================
// LOAD ITEMS ON PAGE LOAD
// ============================================
loadItems();
```

---

## 6. Run Everything

### Terminal 1 - Start API:
```bash
python run.py
```

### Terminal 2 - Start Simple HTTP Server (for static files without CORS issues):
```bash
# From project root
cd static
python -m http.server 5500
```

### Open in Browser:
- **Frontend**: http://localhost:5500
- **API Docs**: http://localhost:8000/docs

---

## 7. Visual Summary

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        REQUEST FLOW                                     │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Browser (localhost:5500)                                               │
│       │                                                                 │
│       │ fetch("http://localhost:8000/api/v1/items/", {                  │
│       │     method: "POST",                                             │
│       │     body: JSON.stringify({name: "Laptop", price: 999})         │
│       │ })                                                              │
│       │                                                                 │
│       ▼                                                                 │
│  ┌─────────────────────────────────────────────┐                       │
│  │  CORS Middleware                             │                       │
│  │  "Is localhost:5500 allowed?" → YES ✓       │                       │
│  └─────────────────────────────────────────────┘                       │
│       │                                                                 │
│       ▼                                                                 │
│  ┌─────────────────────────────────────────────┐                       │
│  │  Router (app/routers/items.py)              │                       │
│  │  - Receives request                         │                       │
│  │  - Validates with Pydantic (ItemCreate)     │                       │
│  │  - Calls service                            │                       │
│  └─────────────────────────────────────────────┘                       │
│       │                                                                 │
│       ▼                                                                 │
│  ┌─────────────────────────────────────────────┐                       │
│  │  Service (app/services/item_service.py)     │                       │
│  │  - Business logic                           │                       │
│  │  - Database operations                      │                       │
│  │  - Returns data                             │                       │
│  └─────────────────────────────────────────────┘                       │
│       │                                                                 │
│       ▼                                                                 │
│  ┌─────────────────────────────────────────────┐                       │
│  │  Router                                     │                       │
│  │  - Formats with Pydantic (ItemResponse)     │                       │
│  │  - Returns JSON                             │                       │
│  └─────────────────────────────────────────────┘                       │
│       │                                                                 │
│       ▼                                                                 │
│  Browser receives JSON response                                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 8. Quick Cheat Sheet: Request Body

```python
# POST - Create new data (full body required)
@app.post("/items/")
def create(item: ItemCreate):  # Pydantic validates ALL required fields
    pass

# Request JSON:
{
    "name": "required",
    "price": 10.99
}

# PUT - Update data (partial body allowed)
@app.put("/items/{id}")
def update(id: int, item: ItemUpdate):  # ALL fields optional
    pass

# Request JSON (only send what you want to change):
{
    "price": 15.99
}

# GET/DELETE - No body, use URL parameters
@app.get("/items/")
def get(skip: int = 0):  # Query parameters
    pass

@app.get("/items/{id}")
def get_one(id: int):  # Path parameters
    pass
```

---

Do you want me to explain:
1. **More about Pydantic validation** (regex, custom validators)?
2. **How to add database** (SQLite with SQLAlchemy)?
3. **How to add authentication** (JWT login)?
4. **Something else?**
