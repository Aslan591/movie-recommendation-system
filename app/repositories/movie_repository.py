from sqlalchemy.orm import Session

from app.db.models import Movie
from app.schemas.movie import MovieCreate


def get_movie_by_id(db: Session, movie_id: int) -> Movie | None:
    """Return a movie by its database ID."""
    return db.query(Movie).filter(Movie.id == movie_id).first()


def get_movie_by_title_and_year(
    db: Session,
    title: str,
    release_year: int,
) -> Movie | None:
    """Return a movie by title and release year."""
    return (
        db.query(Movie)
        .filter(
            Movie.title == title,
            Movie.release_year == release_year,
        )
        .first()
    )


def list_movies(db: Session) -> list[Movie]:
    """Return all movies."""
    return db.query(Movie).all()


def create_movie(db: Session, payload: MovieCreate) -> Movie:
    """Create and persist a new movie."""
    movie = Movie(
        title=payload.title,
        genres=payload.genres,
        release_year=payload.release_year,
    )

    db.add(movie)
    db.commit()
    db.refresh(movie)

    return movie