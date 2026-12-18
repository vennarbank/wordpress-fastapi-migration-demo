from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from fastapi import Body, Depends, FastAPI, Header, HTTPException, Query, Request, Response
from passlib.context import CryptContext
from pydantic import BaseModel, Field
from sqlalchemy import JSON, Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

# Deployment code must provide these values before enabling database or token operations.
DATABASE_URL: str | None = None
JWT_SIGNING_KEY: str | None = None
JWT_ALGORITHM = "HS256"

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class Base(DeclarativeBase):
    pass


class Entity(Base):
    __tablename__ = "wp_entities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_type: Mapped[str] = mapped_column(String(32), index=True)
    data: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class EntityInput(BaseModel):
    data: dict[str, Any] = Field(default_factory=dict)


app = FastAPI(title="WordPress-compatible REST API", version="1.0.0")
_engine_url: str | None = None
_engine = None
_session_factory = None


def get_db():
    global _engine_url, _engine, _session_factory
    if not DATABASE_URL:
        raise HTTPException(503, "Database configuration is unavailable")
    if _engine_url != DATABASE_URL:
        if _engine is not None:
            _engine.dispose()
        _engine = create_engine(DATABASE_URL, pool_pre_ping=True)
        _session_factory = sessionmaker(bind=_engine, expire_on_commit=False)
        _engine_url = DATABASE_URL
    with _session_factory() as session:
        yield session


def issue_token(user_id: int, capabilities: list[str], expires_in: int = 3600) -> str:
    if not JWT_SIGNING_KEY:
        raise RuntimeError("JWT signing configuration is unavailable")
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user_id), "capabilities": capabilities,
                       "iat": now, "exp": now + timedelta(seconds=expires_in)},
                      JWT_SIGNING_KEY, algorithm=JWT_ALGORITHM)


def current_claims(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    if not JWT_SIGNING_KEY or not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Bearer authentication required")
    try:
        claims = jwt.decode(authorization[7:], JWT_SIGNING_KEY, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(401, "Invalid bearer token") from exc
    if not isinstance(claims.get("sub"), str) or not claims["sub"].isdigit():
        raise HTTPException(401, "Invalid bearer token subject")
    return claims


def require_capability(capability: str, claims: dict[str, Any]) -> None:
    if capability not in claims.get("capabilities", []):
        raise HTTPException(403, "Sorry, you are not allowed to do that.")


def valid_category_slug(slug: str) -> bool:
    return re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) is not None


def valid_ability_name(name: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/-]+", name) is not None


def paginate(items: list[Any], page: int, per_page: int) -> tuple[list[Any], int, int]:
    if page < 1 or not 1 <= per_page <= 100:
        raise ValueError("invalid pagination")
    total = len(items)
    pages = (total + per_page - 1) // per_page
    start = (page - 1) * per_page
    return items[start:start + per_page], total, pages


def validate_image_sizes(value: Any, registered: set[str]) -> list[str]:
    sizes = [value] if isinstance(value, str) else value
    if not isinstance(sizes, list) or not sizes or any(not isinstance(s, str) or not s for s in sizes):
        raise ValueError("image_size must contain non-empty size names")
    if any(s not in registered for s in sizes):
        raise ValueError("Unknown image size")
    return sizes


def validate_finalization(entries: Any, registered: set[str]) -> None:
    if not isinstance(entries, list) or len(entries) > 100:
        raise ValueError("sub_sizes must be an array of at most 100 entries")
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Each sub-size must be an object")
        validate_image_sizes(entry.get("image_size"), registered)
        for field in ("width", "height", "filesize"):
            if field in entry and (type(entry[field]) is not int or entry[field] <= 0):
                raise ValueError(f"{field} must be a positive integer")
        for field in ("file", "original_image"):
            if field in entry and (not isinstance(entry[field], str) or not entry[field]):
                raise ValueError(f"{field} must be non-empty")
        if "mime_type" in entry and (not isinstance(entry["mime_type"], str) or not entry["mime_type"].startswith("image/")):
            raise ValueError("mime_type must begin with image/")


def validate_block_name(name: str) -> bool:
    return re.fullmatch(r"[a-z]+(?:-[a-z]+)?/[a-z]+(?:-[a-z]+)?", name) is not None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


ENTITY_TYPES = ("posts", "pages", "users", "comments", "categories", "tags", "media", "widgets", "options", "widget-types", "abilities", "application-passwords", "attachments")

REGISTERED_BLOCK_TYPES = {
    "core/paragraph": {"name": "core/paragraph", "title": "Paragraph", "category": "text"},
    "core/group": {"name": "core/group", "title": "Group", "category": "design"},
}


def collection(entity_type: str, request: Request, response: Response, page: int, per_page: int,
               claims: dict[str, Any], db: Session):
    require_capability("read", claims)
    rows = db.scalars(select(Entity).where(Entity.entity_type == entity_type).order_by(Entity.id)).all()
    values = [{"id": r.id, **r.data} for r in rows]
    selected, total, pages = paginate(values, page, per_page)
    response.headers["X-WP-Total"] = str(total)
    response.headers["X-WP-TotalPages"] = str(pages)
    return Response(status_code=200, headers=dict(response.headers)) if request.method == "HEAD" else selected


def register_entity_routes(entity_type: str) -> None:
    path = f"/wp-json/wp/v2/{entity_type}"
    item = path + "/{item_id}"

    def listing(request: Request, response: Response, page: int = Query(1, ge=1), per_page: int = Query(50, ge=1, le=100), claims=Depends(current_claims), db: Session = Depends(get_db)):
        return collection(entity_type, request, response, page, per_page, claims, db)

    def create(payload: EntityInput, claims=Depends(current_claims), db: Session = Depends(get_db)):
        require_capability("edit_posts", claims)
        if entity_type == "categories" and not valid_category_slug(payload.data.get("slug", "")):
            raise HTTPException(400, "Invalid category slug")
        row = Entity(entity_type=entity_type, data=payload.data)
        db.add(row); db.commit(); db.refresh(row)
        return {"id": row.id, **row.data}

    def read(item_id: int, claims=Depends(current_claims), db: Session = Depends(get_db)):
        require_capability("read", claims)
        row = db.get(Entity, item_id)
        if row is None or row.entity_type != entity_type:
            raise HTTPException(404, "Resource not found")
        return {"id": row.id, **row.data}

    app.add_api_route(path, listing, methods=["GET", "HEAD"], name=f"list_{entity_type}")
    app.add_api_route(path, create, methods=["POST"], status_code=201, name=f"create_{entity_type}")
    app.add_api_route(item, read, methods=["GET"], name=f"read_{entity_type}")


for _type in ENTITY_TYPES:
    register_entity_routes(_type)


@app.api_route("/wp-json/wp/v2/posts/{parent_id}/autosaves", methods=["GET", "HEAD", "POST"])
def autosaves(parent_id: int, request: Request, payload: EntityInput | None = Body(default=None), claims=Depends(current_claims), db: Session = Depends(get_db)):
    require_capability("edit_post", claims)
    parent = db.get(Entity, parent_id)
    if parent is None or parent.entity_type != "posts":
        raise HTTPException(404, detail={"code": "rest_post_invalid_id"})
    user_id = int(claims["sub"])
    rows = db.scalars(select(Entity).where(Entity.entity_type == "autosave", Entity.data["parent_id"].as_integer() == parent_id).order_by(Entity.id)).all()
    # Autosaves are private to their owning user, including collection reads.
    owned_rows = [row for row in rows if row.data.get("author_id") == user_id]
    if request.method == "HEAD":
        return Response(status_code=200)
    if request.method == "GET":
        return [{"id": row.id, **row.data.get("data", {})} for row in owned_rows]
    data = payload.data if payload else {}
    row = next((item for item in owned_rows if item.data.get("author_id") == user_id), None)
    if row is None:
        row = Entity(entity_type="autosave", data={"parent_id": parent_id, "author_id": user_id, "data": data})
        db.add(row)
    else:
        row.data = {"parent_id": parent_id, "author_id": user_id, "data": data}
    db.commit()
    db.refresh(row)
    return {"id": row.id, **data}


@app.get("/wp-json/wp/v2/posts/{parent_id}/autosaves/{autosave_id}")
def get_autosave(parent_id: int, autosave_id: int, claims=Depends(current_claims), db: Session = Depends(get_db)):
    require_capability("edit_post", claims)
    row = db.get(Entity, autosave_id)
    if parent_id < 1 or row is None or row.entity_type != "autosave" or row.data.get("parent_id") != parent_id:
        raise HTTPException(404, detail={"code": "rest_post_no_autosave"})
    if row.data.get("author_id") != int(claims["sub"]):
        raise HTTPException(403, "Sorry, you are not allowed to read this autosave.")
    return {"id": row.id, **row.data.get("data", {})}


@app.api_route("/wp-json/wp/v2/block-types", methods=["GET", "HEAD"])
def block_types(request: Request, claims=Depends(current_claims), namespace: str | None = Query(default=None)):
    require_capability("edit_posts", claims)
    blocks = [block for name, block in REGISTERED_BLOCK_TYPES.items() if namespace is None or name.startswith(namespace + "/")]
    return Response(status_code=200) if request.method == "HEAD" else blocks


@app.api_route("/wp-json/wp/v2/block-types/{namespace}/{name}", methods=["GET", "HEAD"])
def get_block_type(namespace: str, name: str, request: Request, claims=Depends(current_claims)):
    require_capability("edit_posts", claims)
    block = REGISTERED_BLOCK_TYPES.get(f"{namespace}/{name}")
    if block is None:
        raise HTTPException(404, detail={"code": "rest_block_type_invalid"})
    return Response(status_code=200) if request.method == "HEAD" else block


@app.api_route("/wp-json/wp/v2/block-renderer/{block_name:path}", methods=["GET", "POST"])
def render_block(block_name: str, attributes: dict[str, Any] = Body(default={}), claims=Depends(current_claims)):
    require_capability("edit_posts", claims)
    if not validate_block_name(block_name) or block_name not in REGISTERED_BLOCK_TYPES:
        raise HTTPException(404, detail={"code": "block_invalid"})
    # Render registered dynamic blocks; unsupported static blocks are not renderable here.
    if block_name != "core/group":
        raise HTTPException(404, detail={"code": "block_invalid"})
    inner = attributes.get("className", "")
    if not isinstance(inner, str):
        raise HTTPException(400, detail="Invalid block attributes")
    from html import escape
    return {"rendered": f'<div class="{escape(inner, quote=True)}"></div>'}


@app.api_route("/wp-json/wp/v2/{route_name:path}", methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"])
def unsupported_controller_operation(route_name: str):
    raise HTTPException(405, detail={"code": "invalid-method", "message": "Method not allowed"})
