from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.movie import MovieCreate, MovieRead
from app.services.movie_service import create_movie, get_movie, list_movies

router = APIRouter(prefix="/movies", tags=["movies"])


@router.post("/", response_model=MovieRead)
def create_movie_route(
    payload: MovieCreate,
    db: Session = Depends(get_db),
) -> MovieRead:
    """Create a new movie."""
    return create_movie(payload=payload, db=db)


@router.get("/", response_model=list[MovieRead])
def list_movies_route(
    db: Session = Depends(get_db),
) -> list[MovieRead]:
    """Return all movies."""
    return list_movies(db=db)


@router.get("/{movie_id}", response_model=MovieRead)
def get_movie_route(
    movie_id: int,
    db: Session = Depends(get_db),
) -> MovieRead:
    """Return a movie by id."""
    return get_movie(movie_id=movie_id, db=db)