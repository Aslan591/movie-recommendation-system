from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.rating import RatingCreate, RatingRead
from app.services.rating_service import create_rating, get_user_ratings, list_ratings

router = APIRouter(prefix="/ratings", tags=["ratings"])


@router.post("/", response_model=RatingRead)
def create_rating_route(
    payload: RatingCreate,
    db: Session = Depends(get_db),
) -> RatingRead:
    """Create a new rating."""
    return create_rating(payload=payload, db=db)


@router.get("/", response_model=list[RatingRead])
def list_ratings_route(
    db: Session = Depends(get_db),
) -> list[RatingRead]:
    """Return all ratings."""
    return list_ratings(db=db)


@router.get("/users/{user_id}", response_model=list[RatingRead])
def get_user_ratings_route(
    user_id: int,
    db: Session = Depends(get_db),
) -> list[RatingRead]:
    """Return all ratings for a specific user."""
    return get_user_ratings(db=db, user_id=user_id)