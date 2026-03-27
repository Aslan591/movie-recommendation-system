from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.recommendation import RecommendationResponse
from app.services.recommendation_service import get_recommendations_for_user

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/users/{user_id}", response_model=RecommendationResponse)
def get_recommendations_route(
    user_id: int,
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> RecommendationResponse:
    """Return top-N recommendations for a user."""
    return get_recommendations_for_user(user_id=user_id, limit=limit, db=db)