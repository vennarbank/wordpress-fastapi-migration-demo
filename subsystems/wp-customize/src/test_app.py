from fastapi.testclient import TestClient

from app import app
from db import postgres_engine
from legacy import bearer_capabilities, customize_args, discovered_widget_settings, hash_password, menu_request_types, menu_search_values, post_value, verify_password, widget_setting_type


def test_health():
    # covers: R8
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_customizer_defaults_and_theme_precedence():
    # covers: R1
    result = customize_args({"theme": "chosen"}, {"customize_theme": "ignored"}, block_theme=True)
    assert result["theme"] == "chosen"
    assert result["components"] == ["nav_menus"]
    assert result["settings_previewed"] and result["branching"]
    assert not result["autosaved"] and not result["previewing"]
    assert len(result["changeset_uuid"]) == 36


def test_widget_recognition_and_deduplication():
    # covers: R5
    assert widget_setting_type("widget_text[3]") == "widget"
    assert widget_setting_type("sidebars_widgets[footer]") == "sidebar"
    assert widget_setting_type("unknown") is None
    assert discovered_widget_settings({"widget_text[3]": 1, "bad": 2}) == ["widget_text[3]"]


def test_boolean_and_theme_validation():
    # covers: R1
    assert customize_args({"settings_previewed": "false", "autosaved": "0"})["settings_previewed"] is False
    assert customize_args({"theme": "bad/theme"})["theme"] == "default"
    assert customize_args({"theme": "my.theme"})["theme"] == "my.theme"
    assert customize_args({"changeset_uuid": ""})["changeset_uuid"] == ""
    assert customize_args({"messenger_channel": None})["messenger_channel"] == ""


def test_menu_input_normalization():
    # covers: R3, R4
    assert menu_request_types({"type": "POST", "object": "Page"}) == [{"type": "post", "object": "page"}]
    assert menu_request_types({"type": "!!!", "object": "Page"}) is None
    assert menu_request_types({}) is None
    assert menu_search_values(" hello &amp; goodbye ", -2) == ("hello & goodbye", 2)
    assert menu_search_values("", 1) is None


def test_post_value_unslashes_nested_values_and_preserves_default():
    # covers: R5
    assert post_value({}, "missing", "fallback") == "fallback"
    assert post_value({"value": r"a\\b\'c"}, "value") == "a\\b'c"
    assert post_value({"value": [r"x\'y"]}, "value") == ["x'y"]


def test_postgresql_only_engine_configuration():
    # covers: R11
    import pytest

    with pytest.raises(ValueError):
        postgres_engine("sqlite:///not-postgres.db")
    engine = postgres_engine("postgresql+psycopg://user:password@localhost/database")
    assert engine.dialect.name == "postgresql"
    engine.dispose()


def test_password_hashing_uses_passlib():
    # covers: R10
    encoded = hash_password("test password")
    assert encoded != "test password"
    assert verify_password("test password", encoded)
    assert not verify_password("wrong password", encoded)


def test_pyjwt_role_mapping():
    # covers: R10
    import jwt
    token = jwt.encode({"roles": ["editor"], "exp": 4102444800, "iss": "legacy-api", "aud": "legacy-api"}, "test-secret", algorithm="HS256")
    assert bearer_capabilities("Bearer " + token, key="test-secret") == {"edit_theme_options"}


def test_wp_resource_scope_and_protected_menu_endpoint():
    # covers: R8, R10
    client = TestClient(app)
    assert client.get("/wp-json/wp/v2/posts").status_code == 200
    assert client.get("/wp-json/wp/v2/options").json() == []
    assert client.get("/wp-json/wp/v2/customize/search").status_code == 403


def test_menu_requests_require_matching_customizer_nonce():
    # covers: R2
    client = TestClient(app)
    app.state.customize_menus_nonce = "trusted-test-nonce"
    try:
        response = client.get(
            "/wp-json/wp/v2/customize/available-items",
            headers={"X-Customize-Menus-Nonce": "wrong"},
        )
        assert response.status_code == 200
        assert response.json() == -1
        response = client.get(
            "/wp/v2/customize/search",
            headers={"X-Customize-Menus-Nonce": "wrong"},
        )
        assert response.status_code == 403
    finally:
        app.state.customize_menus_nonce = None
