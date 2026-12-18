from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.models import Content


client = TestClient(app)


def test_health_endpoint():
    # covers: epic requirement to expose /health
    response = client.get("/health")
    assert response.status_code == 200


def test_header_image_reference_validation_and_authorization():
    # covers: Header image epic valid reference, invalid reference, and denied access
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    with factory() as db:
        db.add(Content(kind="media", title="image", status="publish", extra={"mime_type": "image/png", "url": "https://example.test/image.png"}))
        db.commit()
        attachment_id = db.query(Content.id).filter_by(kind="media").scalar()

    def override_db():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    try:
        app.dependency_overrides[next(dep for route in app.routes if getattr(route, "path", "") == "/wp-json/wp/v2/customizer/header-image" for dep in route.dependant.dependencies if getattr(dep.call, "__name__", "") == "check").call] = lambda: {"sub": "editor", "role": "editor"}
        response = client.post("/wp-json/wp/v2/customizer/header-image", json={"attachment_id": attachment_id})
        assert response.status_code == 200
        assert response.json()["attachment_id"] == attachment_id
        invalid = client.post("/wp-json/wp/v2/customizer/header-image", json={"attachment_id": 9999})
        assert invalid.status_code == 404
        app.dependency_overrides.clear()
        denied = client.post("/wp-json/wp/v2/customizer/header-image", json={"attachment_id": attachment_id})
        assert denied.status_code == 401
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
