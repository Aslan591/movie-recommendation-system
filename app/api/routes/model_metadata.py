from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.model_metadata import ModelMetadataCreate, ModelMetadataRead
from app.services.model_metadata_service import (
    create_model_metadata,
    get_active_model_metadata,
    get_model_metadata_by_version,
    list_model_metadata,
)

router = APIRouter(prefix="/model-metadata", tags=["model-metadata"])


@router.post("/", response_model=ModelMetadataRead)
def create_model_metadata_route(
    payload: ModelMetadataCreate,
    db: Session = Depends(get_db),
) -> ModelMetadataRead:
    """Create model metadata entry."""
    return create_model_metadata(payload=payload, db=db)


@router.get("/", response_model=list[ModelMetadataRead])
def list_model_metadata_route(
    db: Session = Depends(get_db),
) -> list[ModelMetadataRead]:
    """Return all model metadata records."""
    return list_model_metadata(db=db)


@router.get("/active", response_model=ModelMetadataRead)
def get_active_model_metadata_route(
    db: Session = Depends(get_db),
) -> ModelMetadataRead:
    """Return active model metadata."""
    return get_active_model_metadata(db=db)


@router.get("/{model_version}", response_model=ModelMetadataRead)
def get_model_metadata_route(
    model_version: str,
    db: Session = Depends(get_db),
) -> ModelMetadataRead:
    """Return model metadata by version."""
    return get_model_metadata_by_version(model_version=model_version, db=db)