"""PostgreSQL SQLAlchemy engine construction; caller supplies the connection URL."""
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


def postgres_engine(url: str) -> Engine:
    if not url.startswith(("postgresql://", "postgresql+psycopg://")):
        raise ValueError("Use a PostgreSQL URL with the psycopg driver")
    return create_engine(url, pool_pre_ping=True)
