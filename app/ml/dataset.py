from __future__ import annotations

import pandas as pd
from sqlalchemy.orm import Session
from surprise import Dataset, Reader
from surprise.model_selection import train_test_split

from app.db.models import Rating

RATING_COLUMNS = ["user_id", "movie_id", "rating"]
RATING_COLUMNS_WITH_TIMESTAMP = ["user_id", "movie_id", "rating", "created_at"]
RATING_SCALE = (0.5, 5.0)


def load_ratings_dataframe(
    db: Session,
    include_timestamps: bool = False,
) -> pd.DataFrame:
    """
    Load ratings from the database into a pandas DataFrame.

    Args:
        db: Active SQLAlchemy session.
        include_timestamps: Whether to include created_at for time-aware evaluation.

    Returns:
        pd.DataFrame: Ratings DataFrame.
    """
    if include_timestamps:
        rows = (
            db.query(
                Rating.user_id,
                Rating.movie_id,
                Rating.rating,
                Rating.created_at,
            )
            .all()
        )

        df = pd.DataFrame(rows, columns=RATING_COLUMNS_WITH_TIMESTAMP)
        validate_ratings_dataframe(df, require_timestamp=True)
        return df

    rows = (
        db.query(
            Rating.user_id,
            Rating.movie_id,
            Rating.rating,
        )
        .all()
    )

    df = pd.DataFrame(rows, columns=RATING_COLUMNS)
    validate_ratings_dataframe(df)
    return df


def validate_ratings_dataframe(
    df: pd.DataFrame,
    require_timestamp: bool = False,
) -> None:
    """
    Validate structure and values of the ratings DataFrame.

    Args:
        df: Ratings DataFrame.
        require_timestamp: Whether created_at is required.

    Raises:
        ValueError: If validation fails.
    """
    if df.empty:
        raise ValueError("Ratings DataFrame is empty.")

    required_columns = list(RATING_COLUMNS)
    if require_timestamp:
        required_columns.append("created_at")

    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df[required_columns].isnull().any().any():
        raise ValueError("Ratings DataFrame contains null values.")

    min_rating, max_rating = RATING_SCALE
    if ((df["rating"] < min_rating) | (df["rating"] > max_rating)).any():
        raise ValueError(
            f"Rating values must be between {min_rating} and {max_rating}."
        )

    if df.duplicated(subset=["user_id", "movie_id"]).any():
        raise ValueError("Duplicate user_id/movie_id pairs found in ratings data.")


def build_surprise_dataset(df: pd.DataFrame):
    """
    Convert a ratings DataFrame to a Surprise Dataset.

    Args:
        df: Ratings DataFrame.

    Returns:
        Surprise Dataset object.
    """
    validate_ratings_dataframe(df)

    reader = Reader(rating_scale=RATING_SCALE)
    dataset = Dataset.load_from_df(df[RATING_COLUMNS], reader)
    return dataset


def build_surprise_trainset(df: pd.DataFrame):
    """
    Build a full Surprise trainset from a ratings DataFrame.

    Args:
        df: Ratings DataFrame.

    Returns:
        Surprise Trainset.
    """
    dataset = build_surprise_dataset(df)
    trainset = dataset.build_full_trainset()
    return trainset


def build_train_test_split(
    df: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
):
    """
    Backward-compatible random train/test split for Surprise.

    This function is preserved so existing code or tests do not break,
    even though the main trainer now prefers user holdout evaluation.

    Args:
        df: Ratings DataFrame.
        test_size: Fraction of data for test.
        random_state: Random seed.

    Returns:
        tuple: (trainset, testset)
    """
    dataset = build_surprise_dataset(df)
    trainset, testset = train_test_split(
        dataset,
        test_size=test_size,
        random_state=random_state,
    )
    return trainset, testset


def build_user_holdout_split(
    df: pd.DataFrame,
    min_user_ratings: int = 2,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build a more realistic evaluation split:
    for each eligible user, keep the latest rating in test
    and the remaining ratings in train.

    Args:
        df: Ratings DataFrame with created_at.
        min_user_ratings: Minimum number of ratings required per user.

    Returns:
        tuple[pd.DataFrame, pd.DataFrame]: (train_df, test_df)
    """
    validate_ratings_dataframe(df, require_timestamp=True)

    counts_per_user = df.groupby("user_id").size()
    eligible_user_ids = counts_per_user[counts_per_user >= min_user_ratings].index

    if len(eligible_user_ids) == 0:
        raise ValueError(
            "Not enough users with at least 2 ratings for holdout evaluation."
        )

    eligible_df = df[df["user_id"].isin(eligible_user_ids)].copy()
    eligible_df = eligible_df.sort_values(["user_id", "created_at", "movie_id"])

    test_df = eligible_df.groupby("user_id", as_index=False).tail(1).copy()
    train_df = df.drop(index=test_df.index).copy()

    train_df = train_df[RATING_COLUMNS].reset_index(drop=True)
    test_df = test_df[RATING_COLUMNS].reset_index(drop=True)

    validate_ratings_dataframe(train_df)
    validate_ratings_dataframe(test_df)

    return train_df, test_df