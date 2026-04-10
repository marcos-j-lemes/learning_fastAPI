from fastapi import FastAPI, Query, Path
from typing import Optional

app = FastAPI(
    title="das",
    description="a sigle api",
    version="0.5.0"   
)

# ==================================
# PATH PARAMETERS -  Required part URL
@app.get("/users/{user_id}")
def get_user(user_id: int):
    """
    URL: /usr/1
    user_id is REQUIRED and comes from URL path
    """
    return {"user_id": user_id, "message":"Path parameter example"}


# With validation using Path()
@app.get("/products/{product_id}")
def get_product(
    product_id: int = Path(
        ...,                    # ... means REQUIRED
        gt=0,                   # greater than 0
        le=1000,                # less than or equal to 1000
        description="Product ID between 1 and 1000"
    )
):
    return {"product_id": product_id}


# ============================================
# QUERY PARAMETERS - Optional part after ?
# ============================================
@app.get("/search")
def search_items(
    q: Optional[str] = Query(None, description="Search query"),
    limit: int = Query(10, gt=0, le=100, description="Max results"),
    offset: int = Query(0, ge=0, description="Skip first N results")
):
    """
    URL examples:
    /search
    /search?q=iphone
    /search?q=iphone&limit=20
    /search?q=iphone&limit=20&offset=10
    """
    return {
        "query": q,
        "limit": limit,
        "offset": offset,
        "message": "Query parameters example"
    }
    
#============================================
# COMBINED - Path + Query Parameters
# ============================================
@app.get("/users/{user_id}/posts")
def get_user_posts(
    user_id: int = Path(..., gt=0),
    published: bool = Query(False, description="Filter by published status"),
    limit: int = Query(10, ge=1, le=50)
):
    """
    URL: /users/5/posts?published=true&limit=20
    """
    return {
        "user_id": user_id,
        "published": published,
        "limit": limit
    }


