from sqlalchemy.orm import Session

from app.db.models import ModelMetadata, Movie, Rating, User
from app.db.session import SessionLocal


DEMO_USERS = [
    User(username="alice"),
    User(username="bob"),
    User(username="charlie"),
]

DEMO_MOVIES = [
    Movie(title="The Matrix", genres="Action,Sci-Fi", release_year=1999),
    Movie(title="Inception", genres="Action,Sci-Fi,Thriller", release_year=2010),
    Movie(title="Interstellar", genres="Adventure,Drama,Sci-Fi", release_year=2014),
    Movie(title="The Dark Knight", genres="Action,Crime,Drama", release_year=2008),
]


def init_db(db: Session) -> None:
    """
    Seed a minimal demo dataset if the database is still empty.
    """
    existing_user = db.query(User).first()
    if existing_user is not None:
        return

    users = [User(username=user.username) for user in DEMO_USERS]
    movies = [
        Movie(
            title=movie.title,
            genres=movie.genres,
            release_year=movie.release_year,
        )
        for movie in DEMO_MOVIES
    ]

    db.add_all(users)
    db.add_all(movies)
    db.commit()

    for user in users:
        db.refresh(user)

    for movie in movies:
        db.refresh(movie)

    ratings = [
        Rating(user_id=users[0].id, movie_id=movies[0].id, rating=5.0),
        Rating(user_id=users[0].id, movie_id=movies[1].id, rating=4.5),
        Rating(user_id=users[1].id, movie_id=movies[0].id, rating=4.0),
        Rating(user_id=users[1].id, movie_id=movies[2].id, rating=5.0),
        Rating(user_id=users[2].id, movie_id=movies[1].id, rating=4.0),
        Rating(user_id=users[2].id, movie_id=movies[3].id, rating=5.0),
    ]

    db.add_all(ratings)
    db.add(
        ModelMetadata(
            model_name="surprise_svd",
            model_version="baseline-v1",
            artifact_path="artifacts/models/recommender.pkl",
            train_rows=len(ratings),
            n_users=len(users),
            n_movies=len(movies),
            rmse=None,
            is_active=True,
        )
    )
    db.commit()


def main() -> None:
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()