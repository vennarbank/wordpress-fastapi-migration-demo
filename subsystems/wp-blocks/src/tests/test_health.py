from fastapi.testclient import TestClient

from app.models import Resource
from app.main import (
    JWT_SIGNING_KEY,
    JWT_ALGORITHM,
    app,
    create_access_token,
    has_capability,
    hash_password,
    verify_password,
)
import jwt

client = TestClient(app)


def test_health_is_successful():
    # covers: GET /health returns a successful response when the API is available.
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_writes_require_bearer_auth():
    # covers: JWT Bearer authentication rejects missing authentication for protected writes.
    response = client.post("/wp-json/wp/v2/posts", json={"id": 1, "title": "Test"})
    assert response.status_code == 401


def test_invalid_bearer_token_is_rejected():
    # covers: Protected operations reject invalid JWT Bearer tokens.
    response = client.post(
        "/wp-json/wp/v2/posts",
        json={"id": 1},
        headers={"Authorization": "Bearer invalid"},
    )
    assert response.status_code == 401


def test_capability_authorization_and_password_hashing():
    # covers: JWT identity capabilities enforce edit_theme_options and passlib hashes passwords.
    assert has_capability({"role": "subscriber", "capabilities": ["edit_theme_options"]}, "edit_theme_options")
    assert not has_capability({"role": "subscriber", "capabilities": []}, "edit_theme_options")
    assert has_capability({"role": "administrator", "capabilities": []}, "edit_theme_options")
    hashed = hash_password("correct horse")
    assert hashed != "correct horse"
    assert verify_password("correct horse", hashed)
    assert not verify_password("wrong", hashed)


def test_access_token_contains_role_and_capabilities():
    # covers: Authentication tokens carry the identity and role/capability claims used by RBAC.
    token = create_access_token("editor-1", "editor", ["edit_theme_options"])
    claims = jwt.decode(token, JWT_SIGNING_KEY, algorithms=[JWT_ALGORITHM])
    assert claims["sub"] == "editor-1"
    assert claims["role"] == "editor"
    assert claims["capabilities"] == ["edit_theme_options"]


def test_resource_persistence_has_stable_unique_identifiers():
    # covers: Each specified entity has a persisted representation with a stable primary identifier.
    assert Resource.__table__.primary_key.columns.keys() == ["id"]
    assert {"kind", "resource_id", "data"}.issubset(Resource.__table__.columns.keys())
    assert any(
        {"kind", "resource_id"}.issubset(constraint.columns.keys())
        for constraint in Resource.__table__.constraints
        if constraint.name == "uq_resource_kind_id"
    )


def test_required_resource_routes_are_registered():
    # covers: The service provides route families for all nine specified WordPress entities.
    paths = {route.path for route in app.routes}
    for kind in ("posts", "pages", "users", "comments", "categories", "tags", "media", "widgets", "options"):
        assert f"/wp-json/wp/v2/{kind}" in paths
        assert f"/wp-json/wp/v2/{kind}/{{resource_id}}" in paths
