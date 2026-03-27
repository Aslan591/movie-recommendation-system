from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Any

from app.core.config import settings


ARTIFACTS_DIR = Path(settings.artifacts_dir)
MODELS_DIR = Path(settings.models_dir)
METADATA_DIR = Path(settings.metadata_dir)
DEFAULT_MODEL_PATH = Path(settings.model_path)


def ensure_artifacts_dirs() -> None:
    """
    Create all required artifact directories if they do not exist.

    This function guarantees that the root artifacts directory,
    the models directory, and the metadata directory are available
    before saving files into them.
    """
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)


def _validate_model_version(model_version: str) -> str:
    """
    Validate and normalize a model version string.

    Args:
        model_version: Raw model version provided by the caller.

    Returns:
        Sanitized model version string with spaces replaced by underscores.

    Raises:
        ValueError: If model_version is empty or contains only whitespace.
    """
    if not model_version or not model_version.strip():
        raise ValueError("Model version cannot be empty.")

    return model_version.strip().replace(" ", "_")


def build_model_artifact_path(model_version: str) -> Path:
    """
    Build the file path for a serialized model artifact.

    Args:
        model_version: Version identifier of the model.

    Returns:
        Path to the model artifact file.

    Example:
        model_version='svd-v1' -> artifacts/models/recommender_svd-v1.pkl
    """
    ensure_artifacts_dirs()
    safe_version = _validate_model_version(model_version)
    return MODELS_DIR / f"recommender_{safe_version}.pkl"


def build_metadata_artifact_path(model_version: str) -> Path:
    """
    Build the file path for a metadata JSON file.

    Args:
        model_version: Version identifier of the model.

    Returns:
        Path to the metadata JSON file.

    Example:
        model_version='svd-v1' -> artifacts/metadata/metadata_svd-v1.json
    """
    ensure_artifacts_dirs()
    safe_version = _validate_model_version(model_version)
    return METADATA_DIR / f"metadata_{safe_version}.json"


def save_artifact(artifact: Any, path: str | Path) -> Path:
    """
    Serialize and save a Python object as a binary artifact.

    Args:
        artifact: Python object to serialize.
        path: Target file path.

    Returns:
        Final path where the artifact was saved.
    """
    target_path = Path(path)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    with target_path.open("wb") as file:
        pickle.dump(artifact, file)

    return target_path


def load_artifact(path: str | Path) -> Any:
    """
    Load a serialized Python object from disk.

    Args:
        path: Path to the artifact file.

    Returns:
        Deserialized Python object.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    target_path = Path(path)

    if not target_path.exists():
        raise FileNotFoundError(f"Artifact file not found: {target_path}")

    with target_path.open("rb") as file:
        return pickle.load(file)


def save_metadata_file(metadata: dict[str, Any], path: str | Path) -> Path:
    """
    Save model metadata as a formatted JSON file.

    Args:
        metadata: Metadata dictionary to write.
        path: Target JSON file path.

    Returns:
        Final path where the metadata was saved.
    """
    target_path = Path(path)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    with target_path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, ensure_ascii=False, indent=4)

    return target_path


def load_metadata_file(path: str | Path) -> dict[str, Any]:
    """
    Load model metadata from a JSON file.

    Args:
        path: Path to the metadata file.

    Returns:
        Parsed metadata dictionary.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    target_path = Path(path)

    if not target_path.exists():
        raise FileNotFoundError(f"Metadata file not found: {target_path}")

    with target_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_default_model_path() -> Path:
    """
    Return the default path for the active model artifact.

    This helper also ensures that the parent directory exists.

    Returns:
        Path to the default model file.
    """
    ensure_artifacts_dirs()
    DEFAULT_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    return DEFAULT_MODEL_PATH