from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from app.ml.artifacts import load_artifact
from app.ml.recommender import MovieRecommender, PredictedRecommendation


def _normalize_model_path(model_path: str | Path) -> str:
    return str(Path(model_path).expanduser().resolve())


@lru_cache(maxsize=4)
def _load_recommender_model_cached(model_path: str) -> MovieRecommender:
    model = load_artifact(model_path)

    if not isinstance(model, MovieRecommender):
        raise TypeError("Loaded artifact is not a MovieRecommender instance.")

    if not model.is_trained:
        raise ValueError("Loaded recommender model is not trained.")

    return model


def clear_recommender_cache() -> None:
    """Clear cached recommender models after training or retraining."""
    _load_recommender_model_cached.cache_clear()


def load_recommender_model(model_path: str | Path) -> MovieRecommender:
    normalized_path = _normalize_model_path(model_path)
    return _load_recommender_model_cached(normalized_path)


def predict_single_rating(
    model_path: str | Path,
    user_id: int,
    movie_id: int,
) -> float:
    recommender = load_recommender_model(model_path)
    return recommender.predict_rating(user_id=user_id, movie_id=movie_id)


def recommend_for_user(
    model_path: str | Path,
    user_id: int,
    candidate_movie_ids: list[int],
    top_n: int = 10,
) -> list[PredictedRecommendation]:
    if top_n <= 0:
        raise ValueError("top_n must be greater than 0.")

    if not candidate_movie_ids:
        return []

    recommender = load_recommender_model(model_path)

    recommendations = recommender.recommend_top_n(
        user_id=user_id,
        candidate_movie_ids=candidate_movie_ids,
        top_n=top_n,
    )

    return recommendations