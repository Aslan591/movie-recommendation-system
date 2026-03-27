from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.db.models import ModelMetadata
from app.repositories.model_metadata_repository import (
    create_model,
    deactivate_models,
    get_active_model,
    get_active_models,
    get_model_by_version,
    list_models,
)
from app.schemas.model_metadata import ModelMetadataCreate


def create_model_metadata(
    payload: ModelMetadataCreate,
    db: Session,
) -> ModelMetadata:
    """Create model metadata and optionally switch active model version."""
    existing_model = get_model_by_version(db, payload.model_version)

    if existing_model is not None:
        raise HTTPException(status_code=400, detail="Model version already exists")

    if payload.is_active:
        active_models = get_active_models(db)
        deactivate_models(db, active_models)

    return create_model(db, payload)


def list_model_metadata(db: Session) -> list[ModelMetadata]:
    """Return all stored model metadata records."""
    return list_models(db)


def get_active_model_metadata(db: Session) -> ModelMetadata:
    """Return the currently active model metadata record."""
    active_model = get_active_model(db)

    if active_model is None:
        raise HTTPException(status_code=404, detail="Active model not found")

    return active_model


def get_model_metadata_by_version(
    model_version: str,
    db: Session,
) -> ModelMetadata:
    """Return model metadata by version."""
    model_metadata = get_model_by_version(db, model_version)

    if model_metadata is None:
        raise HTTPException(status_code=404, detail="Model metadata not found")

    return model_metadata