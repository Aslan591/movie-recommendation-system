from __future__ import annotations

from sqlalchemy.orm import Session

from app.db.models import Movie, Rating, User
from app.db.session import SessionLocal
from app.ml.inference import clear_recommender_cache
from app.ml.trainer import train_and_save_model
from app.repositories.model_metadata_repository import (
    create_model,
    deactivate_models,
    get_active_models,
    get_model_by_version,
)
from app.schemas.model_metadata import ModelMetadataCreate


MODEL_VERSION = "svd-v1"


def train_model(db: Session, model_version: str) -> None:
    """
    Train the initial recommendation model and save its metadata.
    """
    existing_model = get_model_by_version(db, model_version)
    if existing_model is not None:
        raise ValueError(f"Model version already exists: {model_version}")

    print("Starting model training...")
    print(f"Model version: {model_version}")

    training_result = train_and_save_model(
        db=db,
        model_version=model_version,
        test_size=0.2,
        random_state=42,
        n_factors=100,
        n_epochs=20,
        lr_all=0.005,
        reg_all=0.02,
    )

    train_rows = db.query(Rating).count()
    total_users = db.query(User).count()
    total_movies = db.query(Movie).count()

    active_models = get_active_models(db)
    if active_models:
        deactivate_models(db, active_models)
        db.commit()

    model_payload = ModelMetadataCreate(
        model_name="surprise_svd",
        model_version=training_result.model_version,
        artifact_path=str(training_result.model_path),
        train_rows=train_rows,
        n_users=total_users,
        n_movies=total_movies,
        rmse=training_result.rmse,
        is_active=True,
    )

    created_model = create_model(db, model_payload)
    clear_recommender_cache()

    print("Training completed successfully.")
    print(f"Model version: {created_model.model_version}")
    print(f"Artifact path: {created_model.artifact_path}")
    print(f"Train rows: {created_model.train_rows}")
    print(f"Users: {created_model.n_users}")
    print(f"Movies: {created_model.n_movies}")
    print(f"RMSE: {training_result.rmse:.4f}")
    print(f"MAE: {training_result.mae:.4f}")
    print(f"HitRate@10: {training_result.hit_rate_at_10:.4f}")
    print(f"Evaluated users: {training_result.evaluated_users}")


def main() -> None:
    """
    Entry point for running initial model training from the command line.
    """
    db = SessionLocal()
    try:
        train_model(db=db, model_version=MODEL_VERSION)
    finally:
        db.close()


if __name__ == "__main__":
    main()