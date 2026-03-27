from pydantic import BaseModel


class RecommendationItem(BaseModel):
    """Single recommended movie item."""

    movie_id: int
    title: str
    genres: str | None = None
    release_year: int | None = None
    predicted_score: float


class RecommendationResponse(BaseModel):
    """Response schema for recommendation results."""

    user_id: int
    model_version: str
    recommendations: list[RecommendationItem]