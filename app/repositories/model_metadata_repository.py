from sqlalchemy.orm import Session

from app.db.models import ModelMetadata
from app.schemas.model_metadata import ModelMetadataCreate


def get_model_by_version(db: Session, model_version: str) -> ModelMetadata | None:
    """Return a model metadata record by its version."""
    return (
        db.query(ModelMetadata)
        .filter(ModelMetadata.model_version == model_version)
        .first()
    )


def get_active_models(db: Session) -> list[ModelMetadata]:
    """Return all active model versions."""
    return (
        db.query(ModelMetadata)
        .filter(ModelMetadata.is_active.is_(True))
        .all()
    )


def get_active_model(db: Session) -> ModelMetadata | None:
    """Return the current active model version."""
    return (
        db.query(ModelMetadata)
        .filter(ModelMetadata.is_active.is_(True))
        .first()
    )


def list_models(db: Session) -> list[ModelMetadata]:
    """Return all stored model metadata records."""
    return db.query(ModelMetadata).all()


def create_model(db: Session, payload: ModelMetadataCreate) -> ModelMetadata:
    """Create and persist a new model metadata record."""
    model_metadata = ModelMetadata(
        model_name=payload.model_name,
        model_version=payload.model_version,
        artifact_path=payload.artifact_path,
        train_rows=payload.train_rows,
        n_users=payload.n_users,
        n_movies=payload.n_movies,
        rmse=payload.rmse,
        is_active=payload.is_active,
    )

    db.add(model_metadata)
    db.commit()
    db.refresh(model_metadata)

    return model_metadata


def deactivate_models(db: Session, models: list[ModelMetadata]) -> None:
    """Mark the provided model records as inactive."""
    for model in models:
        model.is_active = False