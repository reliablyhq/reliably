from typing import Generator

from sqlalchemy.orm import Session

from app.database import SessionLocal

__all__ = ["get_db"]


def get_db() -> Generator[Session, None, None]:
    """
    Yields a session to access to the database

    Close the session upon completion.
    """
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()
