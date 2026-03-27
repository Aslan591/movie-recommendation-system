from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    """Schema for creating a new user."""

    username: str = Field(..., min_length=3, max_length=50)


class UserRead(BaseModel):
    """Schema for returning user data."""

    id: int
    username: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)