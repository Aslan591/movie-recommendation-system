from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import Rating
from app.repositories.movie_repository import get_movie_by_id
from app.repositories.rating_repository import (
    create_rating as create_rating_in_db,
    get_ratings_by_user_id,
    list_ratings as list_ratings_from_db,
)
from app.repositories.user_repository import get_user_by_id
from app.schemas.rating import RatingCreate


def create_rating(payload: RatingCreate, db: Session) -> Rating:
    """Create a rating after validating user and movie existence."""
    user = get_user_by_id(db, payload.user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    movie = get_movie_by_id(db, payload.movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    try:
        return create_rating_in_db(db, payload)
    except IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Rating for this user and movie already exists",
        )


def list_ratings(db: Session) -> list[Rating]:
    """Return all ratings."""
    return list_ratings_from_db(db)


def get_user_ratings(user_id: int, db: Session) -> list[Rating]:
    """Return all ratings for a specific user."""
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return get_ratings_by_user_id(db, user_id)