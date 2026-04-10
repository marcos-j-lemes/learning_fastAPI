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