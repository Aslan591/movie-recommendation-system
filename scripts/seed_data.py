from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.models import Movie, Rating, User
from app.db.session import SessionLocal


DATA_DIR = Path("data/ml-1m")
MOVIES_FILE = DATA_DIR / "movies.dat"
RATINGS_FILE = DATA_DIR / "ratings.dat"


def extract_clean_title(raw_title: str) -> str:
    """
    Remove the release year suffix from a raw MovieLens title.

    Example:
        'Toy Story (1995)' -> 'Toy Story'

    Args:
        raw_title: Original movie title from the dataset.

    Returns:
        str: Clean movie title without the trailing year.
    """
    if raw_title is None:
        return ""

    raw_title = raw_title.strip()

    if raw_title.endswith(")") and len(raw_title) >= 7:
        possible_year = raw_title[-5:-1]
        if raw_title[-6] == "(" and possible_year.isdigit():
            return raw_title[:-7].strip()

    return raw_title


def extract_release_year(raw_title: str) -> int | None:
    """
    Extract the release year from a raw MovieLens title.

    Example:
        'Toy Story (1995)' -> 1995

    Args:
        raw_title: Original movie title from the dataset.

    Returns:
        int | None: Extracted year if present, otherwise None.
    """
    if raw_title is None:
        return None

    raw_title = raw_title.strip()

    if raw_title.endswith(")") and len(raw_title) >= 6:
        possible_year = raw_title[-5:-1]
        if raw_title[-6] == "(" and possible_year.isdigit():
            return int(possible_year)

    return None


def load_movies_dataframe() -> pd.DataFrame:
    """
    Load movies from the MovieLens source file into a DataFrame.

    Returns:
        pd.DataFrame: DataFrame containing movie_id, title, genres, and release_year.

    Raises:
        FileNotFoundError: If the movies source file does not exist.
    """
    if not MOVIES_FILE.exists():
        raise FileNotFoundError(f"Movies file not found: {MOVIES_FILE}")

    movies_df = pd.read_csv(
        MOVIES_FILE,
        sep="::",
        engine="python",
        header=None,
        names=["movie_id", "raw_title", "genres"],
        encoding="latin-1",
    )

    movies_df["title"] = movies_df["raw_title"].apply(extract_clean_title)
    movies_df["release_year"] = movies_df["raw_title"].apply(extract_release_year)

    return movies_df[["movie_id", "title", "genres", "release_year"]]


def load_ratings_dataframe() -> pd.DataFrame:
    """
    Load ratings from the MovieLens source file into a DataFrame.

    Returns:
        pd.DataFrame: DataFrame containing user_id, movie_id, and rating.

    Raises:
        FileNotFoundError: If the ratings source file does not exist.
    """
    if not RATINGS_FILE.exists():
        raise FileNotFoundError(f"Ratings file not found: {RATINGS_FILE}")

    ratings_df = pd.read_csv(
        RATINGS_FILE,
        sep="::",
        engine="python",
        header=None,
        names=["user_id", "movie_id", "rating", "timestamp"],
        encoding="latin-1",
    )

    ratings_df["rating"] = ratings_df["rating"].astype(float)

    return ratings_df[["user_id", "movie_id", "rating"]]


def sync_users_id_sequence(db: Session) -> None:
    """
    Synchronize the PostgreSQL sequence for the users table.

    This is needed because users are inserted with explicit IDs from MovieLens,
    and PostgreSQL must know the latest used value for future auto-increment inserts.
    """
    db.execute(
        text("SELECT setval('users_id_seq', (SELECT COALESCE(MAX(id), 1) FROM users))")
    )
    db.commit()


def seed_users(db: Session, ratings_df: pd.DataFrame) -> None:
    """
    Insert users into the database based on unique user IDs found in ratings.

    Existing users are skipped.

    Args:
        db: Active SQLAlchemy session.
        ratings_df: Ratings DataFrame used to determine which users must exist.
    """
    existing_user_ids = {user_id for (user_id,) in db.query(User.id).all()}
    unique_user_ids = sorted(ratings_df["user_id"].unique())

    users_to_create: list[User] = []

    for user_id in unique_user_ids:
        user_id = int(user_id)

        if user_id in existing_user_ids:
            continue

        users_to_create.append(
            User(
                id=user_id,
                username=f"user_{user_id}",
            )
        )

    if users_to_create:
        db.bulk_save_objects(users_to_create)
        db.commit()

    sync_users_id_sequence(db)


def seed_movies(db: Session, movies_df: pd.DataFrame) -> None:
    """
    Insert movies into the database from the movies DataFrame.

    Existing movies are skipped.

    Args:
        db: Active SQLAlchemy session.
        movies_df: DataFrame containing movie records.
    """
    existing_movie_ids = {movie_id for (movie_id,) in db.query(Movie.id).all()}
    movies_to_create: list[Movie] = []

    for row in movies_df.itertuples(index=False):
        movie_id = int(row.movie_id)

        if movie_id in existing_movie_ids:
            continue

        movies_to_create.append(
            Movie(
                id=movie_id,
                title=row.title,
                genres=row.genres,
                release_year=row.release_year,
            )
        )

    if movies_to_create:
        db.bulk_save_objects(movies_to_create)
        db.commit()


def seed_ratings(db: Session, ratings_df: pd.DataFrame) -> None:
    """
    Insert ratings into the database from the ratings DataFrame.

    Existing (user_id, movie_id) pairs are skipped to avoid duplicates.

    Args:
        db: Active SQLAlchemy session.
        ratings_df: DataFrame containing rating records.
    """
    existing_pairs = {
        (user_id, movie_id)
        for user_id, movie_id in db.query(Rating.user_id, Rating.movie_id).all()
    }

    ratings_to_create: list[Rating] = []

    for row in ratings_df.itertuples(index=False):
        pair = (int(row.user_id), int(row.movie_id))

        if pair in existing_pairs:
            continue

        ratings_to_create.append(
            Rating(
                user_id=int(row.user_id),
                movie_id=int(row.movie_id),
                rating=float(row.rating),
            )
        )

    if ratings_to_create:
        db.bulk_save_objects(ratings_to_create)
        db.commit()


def seed_data() -> None:
    """
    Seed the database with users, movies, and ratings from the MovieLens dataset.

    Workflow:
    1. Load source files into DataFrames.
    2. Insert missing users.
    3. Insert missing movies.
    4. Insert missing ratings.
    5. Print final summary statistics.
    """
    print("Loading MovieLens 1M data...")

    movies_df = load_movies_dataframe()
    ratings_df = load_ratings_dataframe()

    print(f"Movies in file: {len(movies_df)}")
    print(f"Ratings in file: {len(ratings_df)}")
    print(f"Unique users in ratings: {ratings_df['user_id'].nunique()}")

    db = SessionLocal()
    try:
        print("Seeding users...")
        seed_users(db, ratings_df)

        print("Seeding movies...")
        seed_movies(db, movies_df)

        print("Seeding ratings...")
        seed_ratings(db, ratings_df)

        total_users = db.query(User).count()
        total_movies = db.query(Movie).count()
        total_ratings = db.query(Rating).count()

        print("Seed completed successfully.")
        print(f"Users in DB: {total_users}")
        print(f"Movies in DB: {total_movies}")
        print(f"Ratings in DB: {total_ratings}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()