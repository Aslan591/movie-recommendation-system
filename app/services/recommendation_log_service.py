from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.db.models import RecommendationLog
from app.repositories.recommendation_log_repository import (
    create_recommendation_log as create_recommendation_log_in_db,
    get_recommendation_log_by_id as get_recommendation_log_by_id_from_db,
    get_recommendation_logs_by_user_id,
    list_recommendation_logs as list_recommendation_logs_from_db,
)
from app.repositories.user_repository import get_user_by_id
from app.schemas.recommendation_log import RecommendationLogCreate


def create_recommendation_log(
    payload: RecommendationLogCreate,
    db: Session,
) -> RecommendationLog:
    """Create a recommendation log entry for an existing user."""
    user = get_user_by_id(db, payload.user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return create_recommendation_log_in_db(db, payload)


def list_recommendation_logs(db: Session) -> list[RecommendationLog]:
    """Return all recommendation logs."""
    return list_recommendation_logs_from_db(db)


def get_recommendation_log_by_id(log_id: int, db: Session) -> RecommendationLog:
    """Return a recommendation log by ID or raise 404."""
    recommendation_log = get_recommendation_log_by_id_from_db(db, log_id)

    if recommendation_log is None:
        raise HTTPException(status_code=404, detail="Recommendation log not found")

    return recommendation_log


def get_user_recommendation_logs(
    user_id: int,
    db: Session,
) -> list[RecommendationLog]:
    """Return all recommendation logs for a specific user."""
    user = get_user_by_id(db, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return get_recommendation_logs_by_user_id(db, user_id)