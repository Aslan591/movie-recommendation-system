from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import Rating
from app.schemas.rating import RatingCreate


def create_rating(db: Session, payload: RatingCreate) -> Rating:
    """Create and persist a new user rating."""
    rating = Rating(
        user_id=payload.user_id,
        movie_id=payload.movie_id,
        rating=payload.rating,
    )

    db.add(rating)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    db.refresh(rating)
    return rating


def list_ratings(db: Session) -> list[Rating]:
    """Return all ratings."""
    return db.query(Rating).all()


def get_ratings_by_user_id(db: Session, user_id: int) -> list[Rating]:
    """Return all ratings made by a specific user."""
    return db.query(Rating).filter(Rating.user_id == user_id).all()