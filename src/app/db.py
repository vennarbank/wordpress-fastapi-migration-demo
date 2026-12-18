import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# PostgreSQL is the sole database backend. Configuration is supplied by deployment.
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg://localhost/wordpress")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session


def migrate() -> None:
    # Import models before creating tables so their metadata is registered.
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
