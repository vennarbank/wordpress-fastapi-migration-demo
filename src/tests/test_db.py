from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError
import pytest

from app.db import Base, SessionLocal, engine
from app.models import Content


def test_postgresql_persistence_round_trip():
    # covers: epic PostgreSQL persistence path, R30, R32
    assert engine.dialect.name == "postgresql"
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except OperationalError:
        pytest.skip("PostgreSQL is not available for the integration check")

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        row = Content(kind="persistence-check", title="round trip", extra={"safe": True})
        session.add(row)
        session.flush()
        row_id = row.id
        session.commit()

    with SessionLocal() as session:
        stored = session.scalar(select(Content).where(Content.id == row_id))
        assert stored is not None
        assert stored.title == "round trip"
        assert stored.extra == {"safe": True}
        session.delete(stored)
        session.commit()
