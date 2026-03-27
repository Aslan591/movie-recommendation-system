from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RecommendationLogCreate(BaseModel):
    """Schema for creating a recommendation log record."""

    user_id: int = Field(..., gt=0)
    model_version: str = Field(..., min_length=1, max_length=50)
    recommendations_json: str = Field(..., min_length=1)


class RecommendationLogRead(BaseModel):
    """Schema for returning recommendation log records."""

    id: int
    user_id: int
    model_version: str
    recommendations_json: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)