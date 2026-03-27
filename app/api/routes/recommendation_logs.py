from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.recommendation_log import (
    RecommendationLogCreate,
    RecommendationLogRead,
)
from app.services.recommendation_log_service import (
    create_recommendation_log,
    get_recommendation_log_by_id,
    get_user_recommendation_logs,
    list_recommendation_logs,
)

router = APIRouter(prefix="/recommendation-logs", tags=["recommendation-logs"])


@router.post("/", response_model=RecommendationLogRead)
def create_recommendation_log_route(
    payload: RecommendationLogCreate,
    db: Session = Depends(get_db),
) -> RecommendationLogRead:
    """Create a recommendation log entry."""
    return create_recommendation_log(payload=payload, db=db)


@router.get("/", response_model=list[RecommendationLogRead])
def list_recommendation_logs_route(
    db: Session = Depends(get_db),
) -> list[RecommendationLogRead]:
    """Return all recommendation logs."""
    return list_recommendation_logs(db=db)


@router.get("/users/{user_id}", response_model=list[RecommendationLogRead])
def get_user_recommendation_logs_route(
    user_id: int,
    db: Session = Depends(get_db),
) -> list[RecommendationLogRead]:
    """Return recommendation logs for a specific user."""
    return get_user_recommendation_logs(user_id=user_id, db=db)


@router.get("/{log_id}", response_model=RecommendationLogRead)
def get_recommendation_log_route(
    log_id: int,
    db: Session = Depends(get_db),
) -> RecommendationLogRead:
    """Return recommendation log by id."""
    return get_recommendation_log_by_id(log_id=log_id, db=db)