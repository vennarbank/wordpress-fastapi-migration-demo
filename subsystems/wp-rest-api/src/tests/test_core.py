from app.main import app, paginate, valid_ability_name, valid_category_slug, validate_block_name, validate_finalization, validate_image_sizes


def test_validation_contracts():
    # covers: R4, R7 — documented slug, ability, pagination, and media validation.
    assert valid_category_slug("news-2024") and not valid_category_slug("News--2024")
    assert valid_ability_name("media/install") and not valid_ability_name("bad name")
    assert paginate(list(range(5)), 2, 2) == ([2, 3], 5, 3)
    assert paginate(list(range(5)), 4, 2)[0] == []
    assert validate_image_sizes(["thumbnail"], {"thumbnail"}) == ["thumbnail"]
    validate_finalization([{"image_size": "thumbnail", "width": 3, "mime_type": "image/png"}], {"thumbnail"})


def test_registered_routes_and_methods():
    # covers: R1, R8, R10, R11 — route methods and dynamic route shapes are explicit.
    routes = {(r.path, tuple(sorted(r.methods or ()))) for r in app.routes}
    assert ("/health", ("GET",)) in routes
    assert ("/wp-json/wp/v2/posts", ("GET", "HEAD")) in routes
    assert ("/wp-json/wp/v2/posts/{parent_id}/autosaves", ("GET", "HEAD", "POST")) in routes
    assert ("/wp-json/wp/v2/block-types/{namespace}/{name}", ("GET", "HEAD")) in routes
    assert validate_block_name("core/group") and not validate_block_name("Core/Group")


def test_invalid_method_contract():
    # covers: R2 — unsupported controller operations use invalid-method and 405.
    from fastapi import HTTPException
    from app.main import unsupported_controller_operation
    route = next(r for r in app.routes if r.path == "/wp-json/wp/v2/{route_name:path}")
    assert route.methods == {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"}
    try:
        unsupported_controller_operation("posts/1")
    except HTTPException as error:
        assert error.status_code == 405
        assert error.detail["code"] == "invalid-method"
    else:
        raise AssertionError("unsupported operation must fail")
