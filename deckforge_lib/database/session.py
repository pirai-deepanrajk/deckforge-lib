from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

def get_engine(connection_url: str):
    """
    Creates a SQLAlchemy engine based on the connection URL.
    Supports SQLite, PostgreSQL, MySQL.
    """
    connect_args = {}
    if connection_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    
    return create_engine(connection_url, connect_args=connect_args)

def get_db_session(engine) -> Generator[Session, None, None]:
    """
    Provides a transactional scope around a series of operations.
    """
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
