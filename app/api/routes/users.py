from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.user import UserCreate, UserRead
from app.services.user_service import create_user, get_user_by_id

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserRead)
def create_user_route(
    payload: UserCreate,
    db: Session = Depends(get_db),
) -> UserRead:
    """Create a new user."""
    return create_user(db=db, payload=payload)


@router.get("/{user_id}", response_model=UserRead)
def get_user_route(
    user_id: int,
    db: Session = Depends(get_db),
) -> UserRead:
    """Return user by id."""
    return get_user_by_id(db=db, user_id=user_id)