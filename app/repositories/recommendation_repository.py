import json

from sqlalchemy.orm import Session

from app.db.models import Movie, ModelMetadata, Rating, RecommendationLog, User


def get_user_by_id(db: Session, user_id: int) -> User | None:
    """Return a user by ID for recommendation flow."""
    return db.query(User).filter(User.id == user_id).first()


def get_rated_movie_ids_by_user_id(db: Session, user_id: int) -> list[int]:
    """Return IDs of movies already rated by the user."""
    rated_movie_rows = (
        db.query(Rating.movie_id)
        .filter(Rating.user_id == user_id)
        .all()
    )
    return [movie_id for (movie_id,) in rated_movie_rows]


def get_candidate_movies(db: Session, rated_movie_ids: list[int]) -> list[Movie]:
    """Return movies that the user has not rated yet."""
    query = db.query(Movie)

    if rated_movie_ids:
        query = query.filter(~Movie.id.in_(rated_movie_ids))

    return query.order_by(Movie.id.asc()).all()


def get_movies_by_ids(db: Session, movie_ids: list[int]) -> list[Movie]:
    """Return movies by a list of IDs."""
    if not movie_ids:
        return []

    return db.query(Movie).filter(Movie.id.in_(movie_ids)).all()


def get_active_model(db: Session) -> ModelMetadata | None:
    """Return the active model metadata used for recommendation generation."""
    return (
        db.query(ModelMetadata)
        .filter(ModelMetadata.is_active.is_(True))
        .first()
    )


def create_recommendation_log(
    db: Session,
    user_id: int,
    model_version: str,
    recommendations_payload: list[dict],
) -> RecommendationLog:
    """Store a recommendation result snapshot in JSON form."""
    recommendation_log = RecommendationLog(
        user_id=user_id,
        model_version=model_version,
        recommendations_json=json.dumps(
            recommendations_payload,
            ensure_ascii=False,
        ),
    )

    db.add(recommendation_log)
    db.commit()
    db.refresh(recommendation_log)

    return recommendation_log