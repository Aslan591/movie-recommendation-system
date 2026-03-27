from sqlalchemy.orm import Session

from app.db.models import RecommendationLog
from app.schemas.recommendation_log import RecommendationLogCreate


def create_recommendation_log(
    db: Session,
    payload: RecommendationLogCreate,
) -> RecommendationLog:
    """Create and persist a recommendation log entry."""
    recommendation_log = RecommendationLog(
        user_id=payload.user_id,
        model_version=payload.model_version,
        recommendations_json=payload.recommendations_json,
    )

    db.add(recommendation_log)
    db.commit()
    db.refresh(recommendation_log)

    return recommendation_log


def list_recommendation_logs(db: Session) -> list[RecommendationLog]:
    """Return all recommendation logs."""
    return db.query(RecommendationLog).all()


def get_recommendation_log_by_id(
    db: Session,
    log_id: int,
) -> RecommendationLog | None:
    """Return a recommendation log by its ID."""
    return (
        db.query(RecommendationLog)
        .filter(RecommendationLog.id == log_id)
        .first()
    )


def get_recommendation_logs_by_user_id(
    db: Session,
    user_id: int,
) -> list[RecommendationLog]:
    """Return all recommendation logs for a specific user."""
    return (
        db.query(RecommendationLog)
        .filter(RecommendationLog.user_id == user_id)
        .all()
    )