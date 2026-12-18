from fastapi.testclient import TestClient

from app.main import app, create_access_token, get_db


class MemorySession:
    """Small session double for exercising the resource route behavior."""

    def __init__(self):
        self.rows = {}

    def scalars(self, _statement):
        return type("Rows", (), {"all": lambda _self: list(self.rows.values())})()

    def scalar(self, statement):
        # Route statements contain the resource identifier as a bound parameter.
        params = statement.compile().params
        identifier = next((value for value in params.values() if value is not None and value != "posts"), None)
        return self.rows.get(str(identifier))

    def add(self, row):
        self.rows[(row.kind, row.resource_id)] = row

    def commit(self):
        pass

    def rollback(self):
        pass

    def delete(self, row):
        self.rows.pop((row.kind, row.resource_id), None)

    def close(self):
        pass


def test_resource_create_list_update_and_delete():
    # covers: WordPress resource routes persist validated resource data and support CRUD without data loss.
    session = MemorySession()
    app.dependency_overrides[get_db] = lambda: session
    client = TestClient(app)
    headers = {"Authorization": f"Bearer {create_access_token('editor-1', 'editor')}"}
    try:
        created = client.post("/wp-json/wp/v2/posts", json={"id": "42", "title": "First"}, headers=headers)
        assert created.status_code == 201
        assert created.json() == {"id": "42", "title": "First"}
        assert client.get("/wp-json/wp/v2/posts").json() == [created.json()]
        updated = client.put("/wp-json/wp/v2/posts/42", json={"title": "Updated"}, headers=headers)
        assert updated.status_code == 200
        assert updated.json() == {"id": "42", "title": "Updated"}
        deleted = client.delete("/wp-json/wp/v2/posts/42", headers=headers)
        assert deleted.status_code == 204
        assert client.get("/wp-json/wp/v2/posts/42").status_code == 404
    finally:
        app.dependency_overrides.clear()
