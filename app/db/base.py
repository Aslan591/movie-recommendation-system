"""
Import SQLAlchemy Base and all model modules so that Alembic
can discover the full metadata tree.
"""

from app.db.session import Base
from app.db import models  # noqa: F401