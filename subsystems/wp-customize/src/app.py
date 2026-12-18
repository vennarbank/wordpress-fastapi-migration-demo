from __future__ import annotations

from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request

from legacy import bearer_capabilities, menu_request_types, menu_search_values

app = FastAPI(title="Legacy Migration API")
# Supply a signing key through application configuration before enabling JWT auth.
app.state.jwt_secret = None
# Configure this nonce through trusted application setup before enabling menu operations.
app.state.customize_menus_nonce = None


_RESOURCE_NAMES = (
    "posts",
    "pages",
    "users",
    "comments",
    "categories",
    "tags",
    "media",
    "widgets",
    "options",
)


def _capabilities(
    request: Request, authorization: str | None = Header(None)
) -> set[str]:
    if not authorization:
        return set()
    key = request.app.state.jwt_secret
    if not isinstance(key, str) or not key:
        raise HTTPException(status_code=503, detail="authentication is not configured")
    try:
        return bearer_capabilities(authorization, key=key)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="invalid authorization token") from exc


def _theme_editor(capabilities: set[str] = Depends(_capabilities)) -> set[str]:
    if "edit_theme_options" not in capabilities:
        raise HTTPException(status_code=403, detail="edit_theme_options required")
    return capabilities


def _valid_menus_nonce(value: str | None) -> bool:
    expected = app.state.customize_menus_nonce
    return isinstance(value, str) and isinstance(expected, str) and bool(expected) and value == expected


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# The target contract intentionally exposes resource collections without inventing
# undocumented fields or write semantics. Persistence is added behind these stable
# collection boundaries when each resource contract is finalized.
def _collection() -> list[Any]:
    return []


for _name in _RESOURCE_NAMES:
    app.add_api_route(
        f"/wp-json/wp/v2/{_name}",
        _collection,
        methods=["GET"],
        name=f"{_name}_collection",
    )
    app.add_api_route(f"/wp/v2/{_name}", _collection, methods=["GET"], name=f"legacy_{_name}_collection")


@app.get("/wp-json/wp/v2/customize/available-items")
@app.get("/wp/v2/customize/available-items")
def available_items(
    item_types: list[dict[str, Any]] | None = None,
    type: str | None = Query(None),
    object: str | None = Query(None),
    page: int = 0,
    x_customize_nonce: str | None = Header(None),
    customize_menus_nonce: str | None = Header(None, alias="X-Customize-Menus-Nonce"),
    capabilities: set[str] = Depends(_capabilities),
) -> dict[str, Any] | int:
    nonce = x_customize_nonce or customize_menus_nonce
    if "edit_theme_options" not in capabilities or not _valid_menus_nonce(nonce):
        return -1
    requested = {"item_types": item_types, "type": type, "object": object}
    normalized = menu_request_types(requested)
    if normalized is None:
        raise HTTPException(status_code=400, detail="nav_menus_missing_type_or_object_parameter")
    return {"items": {f"{item['type']}:{item['object']}": [] for item in normalized}}


@app.get("/wp-json/wp/v2/customize/search")
@app.get("/wp/v2/customize/search")
def menu_search(
    search: str | None = Query(None),
    page: str = "1",
    customize_menus_nonce: str | None = Header(None, alias="X-Customize-Menus-Nonce"),
    _: set[str] = Depends(_theme_editor),
) -> dict[str, Any]:
    if not _valid_menus_nonce(customize_menus_nonce):
        raise HTTPException(status_code=403, detail="customize-menus nonce required")
    if menu_search_values(search, page) is None:
        raise HTTPException(status_code=400, detail="nav_menus_missing_search_parameter")
    raise HTTPException(status_code=404, detail="No results found.")
