from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "Movie Recommendation System API"
    debug: bool = True

    database_url: str = "postgresql://postgres:postgres@db:5432/movies_db"

    artifacts_dir: str = "artifacts"
    models_dir: str = "artifacts/models"
    metadata_dir: str = "artifacts/metadata"
    model_path: str = "artifacts/models/recommender.pkl"

    secret_key: str = "secretkey123"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()


settings = get_settings()