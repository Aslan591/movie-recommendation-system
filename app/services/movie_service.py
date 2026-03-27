from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.db.models import Movie
from app.repositories.movie_repository import (
    create_movie as create_movie_in_db,
    get_movie_by_id,
    get_movie_by_title_and_year,
    list_movies as list_movies_from_db,
)
from app.schemas.movie import MovieCreate


def create_movie(payload: MovieCreate, db: Session) -> Movie:
    """Create a movie if it does not already exist."""
    existing_movie = get_movie_by_title_and_year(
        db=db,
        title=payload.title,
        release_year=payload.release_year,
    )

    if existing_movie is not None:
        raise HTTPException(status_code=400, detail="Movie already exists")

    return create_movie_in_db(db=db, payload=payload)


def list_movies(db: Session) -> list[Movie]:
    """Return all movies."""
    return list_movies_from_db(db=db)


def get_movie(movie_id: int, db: Session) -> Movie:
    """Return a movie by ID or raise 404."""
    movie = get_movie_by_id(db=db, movie_id=movie_id)

    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    return movie