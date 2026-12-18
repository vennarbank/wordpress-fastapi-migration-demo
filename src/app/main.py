from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .auth import create_token, hash_password, require_role, verify_password
from .customizer.header_images import validate_header_image
from .db import Base, engine, get_db
from .models import Content, User

app = FastAPI(title="WordPress-compatible API foundation", version="1.0.0")

# The foundation owns only the core entity families explicitly named for this epic.
ENTITY_KINDS = ("posts", "pages", "comments", "categories", "tags", "media", "widgets", "options")


class ContentInput(BaseModel):
    model_config = ConfigDict(extra="allow")
    title: str = ""
    content: str = ""
    status: str = "draft"


class UserInput(BaseModel):
    username: str = Field(min_length=1, max_length=60)
    password: str = Field(min_length=8)


class HeaderImageInput(BaseModel):
    attachment_id: int = Field(gt=0)


@app.on_event("startup")
def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/token")
def issue_token(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> dict[str, str]:
    user = db.scalar(select(User).where(User.username == form.username))
    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password", headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": create_token(user.username, user.role), "token_type": "bearer"}


@app.post("/wp-json/wp/v2/users", status_code=201)
def create_user(
    payload: UserInput,
    _: dict = Depends(require_role("administrator")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    user = User(username=payload.username, password_hash=hash_password(payload.password), role="subscriber")
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username already exists") from None
    db.refresh(user)
    return {"id": user.id, "username": user.username, "role": user.role}


@app.get("/wp-json/wp/v2/users")
def list_users(_: dict = Depends(require_role("administrator")), db: Session = Depends(get_db)) -> list[dict[str, Any]]:
    return [{"id": u.id, "username": u.username, "role": u.role} for u in db.scalars(select(User).order_by(User.id))]


def public_content(item: Content) -> dict[str, Any]:
    return {"id": item.id, "title": item.title, "content": item.content, "status": item.status, **(item.extra or {})}


def register_entity(kind: str) -> None:
    root = f"/wp-json/wp/v2/{kind}"

    def listing(
        _: dict = Depends(require_role("editor", "administrator")),
        db: Session = Depends(get_db),
    ):
        return [public_content(row) for row in db.scalars(select(Content).where(Content.kind == kind).order_by(Content.id))]

    def create(payload: ContentInput, _: dict = Depends(require_role("editor", "administrator")), db: Session = Depends(get_db)):
        fields = payload.model_dump()
        known = {key: fields.pop(key) for key in ("title", "content", "status")}
        row = Content(kind=kind, **known, extra=fields)
        db.add(row)
        db.commit()
        db.refresh(row)
        return public_content(row)

    def retrieve(item_id: int, db: Session = Depends(get_db)):
        row = db.scalar(select(Content).where(Content.kind == kind, Content.id == item_id))
        if row is None:
            raise HTTPException(status_code=404, detail="Not found")
        return public_content(row)

    def update(item_id: int, payload: ContentInput, _: dict = Depends(require_role("editor", "administrator")), db: Session = Depends(get_db)):
        row = db.scalar(select(Content).where(Content.kind == kind, Content.id == item_id))
        if row is None:
            raise HTTPException(status_code=404, detail="Not found")
        fields = payload.model_dump(exclude_unset=True)
        for key in ("title", "content", "status"):
            if key in fields:
                setattr(row, key, fields.pop(key))
        row.extra = {**(row.extra or {}), **fields}
        db.commit()
        db.refresh(row)
        return public_content(row)

    def delete(item_id: int, _: dict = Depends(require_role("administrator")), db: Session = Depends(get_db)):
        row = db.scalar(select(Content).where(Content.kind == kind, Content.id == item_id))
        if row is None:
            raise HTTPException(status_code=404, detail="Not found")
        db.delete(row)
        db.commit()
        return Response(status_code=204)

    app.add_api_route(root, listing, methods=["GET"], name=f"list_{kind}")
    app.add_api_route(root, create, methods=["POST"], status_code=201, name=f"create_{kind}")
    app.add_api_route(f"{root}/{{item_id}}", retrieve, methods=["GET"], name=f"get_{kind}")
    app.add_api_route(f"{root}/{{item_id}}", update, methods=["PUT", "PATCH"], name=f"update_{kind}")
    app.add_api_route(f"{root}/{{item_id}}", delete, methods=["DELETE"], status_code=204, name=f"delete_{kind}")


@app.post("/wp-json/wp/v2/customizer/header-image")
def set_header_image(
    payload: HeaderImageInput,
    _: dict = Depends(require_role("editor", "administrator")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    # Resolve and authorize the referenced media before mutating persisted settings.
    image = validate_header_image(db, payload.attachment_id)
    setting = db.scalar(
        select(Content).where(Content.kind == "options", Content.title == "customizer-header-image")
    )
    if setting is None:
        setting = Content(kind="options", title="customizer-header-image", status="publish", extra={})
        db.add(setting)
    setting.extra = {"attachment_id": image["id"], "url": image["url"]}
    db.commit()
    db.refresh(setting)
    return {"attachment_id": image["id"], "url": image["url"]}


for entity_kind in ENTITY_KINDS:
    register_entity(entity_kind)
