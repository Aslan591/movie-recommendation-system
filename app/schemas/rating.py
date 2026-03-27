from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RatingCreate(BaseModel):
    """Schema for creating a user rating."""

    user_id: int = Field(..., gt=0)
    movie_id: int = Field(..., gt=0)
    rating: float = Field(..., ge=0.5, le=5.0)


class RatingRead(BaseModel):
    """Schema for returning rating data."""

    id: int
    user_id: int
    movie_id: int
    rating: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)