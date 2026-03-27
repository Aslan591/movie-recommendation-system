from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.db.models import User
from app.repositories.user_repository import (
    create_user as create_user_in_db,
    get_user_by_id as get_user_by_id_from_db,
    get_user_by_username,
)
from app.schemas.user import UserCreate


def create_user(db: Session, payload: UserCreate) -> User:
    """Create a user if the username is still available."""
    existing_user = get_user_by_username(db, payload.username)

    if existing_user is not None:
        raise HTTPException(status_code=400, detail="Username already exists")

    return create_user_in_db(db, payload)


def get_user_by_id(db: Session, user_id: int) -> User:
    """Return a user by ID or raise 404."""
    user = get_user_by_id_from_db(db, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return user