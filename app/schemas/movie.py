from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MovieCreate(BaseModel):
    """Schema for creating a movie."""

    title: str = Field(..., min_length=1, max_length=255)
    genres: str | None = Field(default=None, max_length=255)
    release_year: int | None = Field(default=None, ge=1888, le=2100)


class MovieRead(BaseModel):
    """Schema for returning movie data."""

    id: int
    title: str
    genres: str | None = None
    release_year: int | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)