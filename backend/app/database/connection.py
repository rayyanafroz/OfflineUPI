from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from backend.app.core.config import settings

# The Engine manages a pool of reusable connections to PostgreSQL.
# pool_pre_ping=True checks if a connection is still alive before using it.
engine = create_engine(settings.database_url, pool_pre_ping=True)

# SessionLocal creates a fresh database session for each incoming HTTP request.
# autocommit=False is CRITICAL for a payment system: it lets us group
# debit + credit + ledger writes into one atomic transaction.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    pass


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that provides a DB session and guarantees cleanup."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()