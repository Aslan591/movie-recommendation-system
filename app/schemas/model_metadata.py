from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ModelMetadataCreate(BaseModel):
    """Schema for creating a model metadata record."""

    model_name: str = Field(..., min_length=1, max_length=100)
    model_version: str = Field(..., min_length=1, max_length=50)
    artifact_path: str = Field(..., min_length=1, max_length=255)

    train_rows: int = Field(..., ge=0)
    n_users: int = Field(..., ge=0)
    n_movies: int = Field(..., ge=0)

    rmse: float | None = Field(default=None, ge=0)
    is_active: bool = False


class ModelMetadataRead(BaseModel):
    """Schema for returning model metadata records."""

    id: int
    model_name: str
    model_version: str
    artifact_path: str

    train_rows: int
    n_users: int
    n_movies: int

    rmse: float | None = None
    is_active: bool
    trained_at: datetime

    model_config = ConfigDict(from_attributes=True)