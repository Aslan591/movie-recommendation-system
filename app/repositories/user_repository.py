from sqlalchemy.orm import Session

from app.db.models import User
from app.schemas.user import UserCreate


def get_user_by_username(db: Session, username: str) -> User | None:
    """Return a user by username."""
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    """Return a user by database ID."""
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, payload: UserCreate) -> User:
    """Create and persist a new user."""
    user = User(username=payload.username)

    db.add(user)
    db.commit()
    db.refresh(user)

    return user