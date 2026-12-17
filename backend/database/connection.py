"""SQLAlchemy engine, session factory, and safe health check."""
from typing import Generator, Tuple
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from backend.core.config import settings
from backend.core.logging_config import logger

Base = declarative_base()

_connect_args = {}
if settings.database_url.startswith("sqlite"):
    _connect_args = {"check_same_thread": False}

_engine_kwargs = {
    "pool_pre_ping": True,
    "connect_args": _connect_args,
}

if not settings.database_url.startswith("sqlite"):
    _engine_kwargs.update(
        {
            "pool_size": 25,       # Keep 25 persistent MySQL connections ready
            "max_overflow": 50,    # Allow up to 75 concurrent DB connections
            "pool_timeout": 30,
            "pool_recycle": 3600,
        }
    )

engine = create_engine(settings.database_url, **_engine_kwargs)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_connection() -> Tuple[bool, str]:
    """Safely verify database connectivity without crashing the server."""
    if not settings.is_db_configured:
        return (
            False,
            "MySQL credentials are not configured yet. Copy .env.example to .env and set DB_PASSWORD.",
        )
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Connected to MySQL database successfully."
    except SQLAlchemyError as exc:
        logger.warning("Database connection check failed: %s", str(exc))
        return (
            False,
            f"Cannot connect to database '{settings.DB_NAME}' on {settings.DB_HOST}:{settings.DB_PORT}. "
            "Ensure MySQL is running and run 'python -m backend.database.init_db'.",
        )
