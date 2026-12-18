from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# PostgreSQL is the sole persistence backend. Applications may override this
# value when constructing an engine for deployment or tests.
DATABASE_URL = "postgresql+psycopg://localhost/wp_api"
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass
