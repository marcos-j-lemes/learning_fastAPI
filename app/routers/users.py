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