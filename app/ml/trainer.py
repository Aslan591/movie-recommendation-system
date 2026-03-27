from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from random import Random

import pandas as pd
from sqlalchemy.orm import Session
from surprise import accuracy

from app.ml.artifacts import (
    build_metadata_artifact_path,
    build_model_artifact_path,
    save_artifact,
    save_metadata_file,
)
from app.ml.dataset import (
    build_surprise_trainset,
    build_user_holdout_split,
    load_ratings_dataframe,
)
from app.ml.recommender import MovieRecommender


@dataclass
class TrainingResult:
    model_path: Path
    rmse: float
    mae: float
    hit_rate_at_10: float
    evaluated_users: int
    train_ratings_count: int
    test_size: float
    model_version: str


def _build_surprise_testset(test_df: pd.DataFrame) -> list[tuple[int, int, float]]:
    return [
        (int(row.user_id), int(row.movie_id), float(row.rating))
        for row in test_df.itertuples(index=False)
    ]


def _compute_hit_rate_at_k(
    recommender: MovieRecommender,
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    all_movie_ids: set[int],
    k: int = 10,
    negative_sample_size: int = 100,
    random_state: int = 42,
) -> tuple[float, int]:
    """
    Approximate HitRate@K using one held-out positive item per user
    against sampled negative items.
    """
    rng = Random(random_state)

    user_seen_movies = (
        train_df.groupby("user_id")["movie_id"]
        .apply(lambda values: set(int(movie_id) for movie_id in values))
        .to_dict()
    )

    hits = 0
    evaluated_users = 0

    for row in test_df.itertuples(index=False):
        user_id = int(row.user_id)
        target_movie_id = int(row.movie_id)

        seen_movies = user_seen_movies.get(user_id, set())
        candidate_pool = list(all_movie_ids - seen_movies - {target_movie_id})

        if not candidate_pool:
            continue

        sample_size = min(negative_sample_size, len(candidate_pool))
        sampled_negative_ids = rng.sample(candidate_pool, sample_size)
        candidate_movie_ids = sampled_negative_ids + [target_movie_id]

        recommendations = recommender.recommend_top_n(
            user_id=user_id,
            candidate_movie_ids=candidate_movie_ids,
            top_n=min(k, len(candidate_movie_ids)),
        )

        recommended_movie_ids = {item.movie_id for item in recommendations}

        if target_movie_id in recommended_movie_ids:
            hits += 1

        evaluated_users += 1

    if evaluated_users == 0:
        return 0.0, 0

    return hits / evaluated_users, evaluated_users


def train_and_save_model(
    db: Session,
    model_version: str,
    test_size: float = 0.2,
    random_state: int = 42,
    n_factors: int = 100,
    n_epochs: int = 20,
    lr_all: float = 0.005,
    reg_all: float = 0.02,
) -> TrainingResult:
    """
    Train, evaluate, and save a recommendation model.

    Note:
        test_size is kept for backward compatibility with existing calls,
        but the current evaluation strategy uses leave-last-rating-per-user.
    """
    if not model_version or not model_version.strip():
        raise ValueError("Model version cannot be empty.")

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1.")

    df_with_timestamps = load_ratings_dataframe(db, include_timestamps=True)

    if len(df_with_timestamps) < 3:
        raise ValueError("At least 3 ratings are required to train and evaluate the model.")

    train_df, test_df = build_user_holdout_split(df_with_timestamps)

    evaluation_trainset = build_surprise_trainset(train_df)

    evaluation_recommender = MovieRecommender(
        n_factors=n_factors,
        n_epochs=n_epochs,
        lr_all=lr_all,
        reg_all=reg_all,
        random_state=random_state,
    )
    evaluation_recommender.train(evaluation_trainset)

    surprise_testset = _build_surprise_testset(test_df)
    predictions = evaluation_recommender.model.test(surprise_testset)

    rmse_value = float(accuracy.rmse(predictions, verbose=False))
    mae_value = float(accuracy.mae(predictions, verbose=False))

    all_movie_ids = set(int(movie_id) for movie_id in df_with_timestamps["movie_id"].unique())
    hit_rate_at_10, evaluated_users = _compute_hit_rate_at_k(
        recommender=evaluation_recommender,
        train_df=train_df,
        test_df=test_df,
        all_movie_ids=all_movie_ids,
        k=10,
        negative_sample_size=100,
        random_state=random_state,
    )

    full_train_df = df_with_timestamps[["user_id", "movie_id", "rating"]].copy()
    full_trainset = build_surprise_trainset(full_train_df)

    final_recommender = MovieRecommender(
        n_factors=n_factors,
        n_epochs=n_epochs,
        lr_all=lr_all,
        reg_all=reg_all,
        random_state=random_state,
    )
    final_recommender.train(full_trainset)

    model_path = build_model_artifact_path(model_version=model_version)
    save_artifact(final_recommender, model_path)

    metadata_path = build_metadata_artifact_path(model_version=model_version)
    save_metadata_file(
        metadata={
            "model_version": model_version.strip(),
            "rmse": rmse_value,
            "mae": mae_value,
            "hit_rate_at_10": hit_rate_at_10,
            "evaluated_users": evaluated_users,
            "train_ratings_count": len(full_train_df),
            "test_size": test_size,
            "evaluation_strategy": "leave-last-rating-per-user",
            "model_path": str(model_path),
        },
        path=metadata_path,
    )

    return TrainingResult(
        model_path=model_path,
        rmse=rmse_value,
        mae=mae_value,
        hit_rate_at_10=hit_rate_at_10,
        evaluated_users=evaluated_users,
        train_ratings_count=len(full_train_df),
        test_size=test_size,
        model_version=model_version.strip(),
    )