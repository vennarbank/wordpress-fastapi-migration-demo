import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.db import DATABASE_URL
from app.models import Content


def test_postgresql_content_persists():
    # covers: epic PostgreSQL connection and persistence path using parameterized ORM operations
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    try:
        with engine.connect() as connection:
            row = Content(kind="persistence-check", title="saved", content="body", status="draft", extra={})
            with Session(engine) as session:
                session.add(row)
                session.commit()
                row_id = row.id
                assert session.scalar(select(Content.title).where(Content.id == row_id)) == "saved"
            with Session(engine) as session:
                assert session.scalar(select(Content.id).where(Content.id == row_id)) == row_id
                session.delete(session.get(Content, row_id))
                session.commit()
    except OperationalError as exc:
        pytest.skip(f"PostgreSQL is required for this persistence check: {exc}")
    finally:
        engine.dispose()
