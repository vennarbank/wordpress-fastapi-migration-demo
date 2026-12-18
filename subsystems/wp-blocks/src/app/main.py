from typing import Any
import secrets

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import Resource

app = FastAPI(title="WordPress-compatible API foundation", version="1.0.0")
password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer = HTTPBearer(auto_error=False)
# Process-local key avoids insecure defaults; tokens must be reissued after restart.
JWT_SIGNING_KEY = secrets.token_urlsafe(32)
JWT_ALGORITHM = "HS256"
RESOURCE_KINDS = ("posts", "pages", "users", "comments", "categories", "tags", "media", "widgets", "options")


class ResourceInput(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str | int | None = None


def route_kind(request: Request, kind: str = "") -> str:
    if kind:
        return kind
    parts = request.url.path.rstrip("/").split("/")
    try:
        index = parts.index("v2")
        return parts[index + 1]
    except (ValueError, IndexError):
        return ""


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_password(password: str) -> str:
    if not password:
        raise ValueError("Password must not be empty")
    return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_context.verify(password, password_hash)
    except (ValueError, TypeError):
        return False


def create_access_token(subject: str, role: str, capabilities: list[str] | None = None) -> str:
    if not subject or not role:
        raise ValueError("Subject and role are required")
    return jwt.encode(
        {"sub": subject, "role": role, "capabilities": capabilities or []},
        JWT_SIGNING_KEY,
        algorithm=JWT_ALGORITHM,
    )


def current_claims(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict[str, Any]:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required", headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = jwt.decode(credentials.credentials, JWT_SIGNING_KEY, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid bearer token", headers={"WWW-Authenticate": "Bearer"}) from None
    if not isinstance(claims.get("sub"), str) or not isinstance(claims.get("role"), str):
        raise HTTPException(status_code=401, detail="Invalid bearer claims")
    return claims


def require_editor(claims: dict[str, Any] = Depends(current_claims)) -> dict[str, Any]:
    if claims["role"] not in {"administrator", "editor", "author"}:
        raise HTTPException(status_code=403, detail="Insufficient role")
    return claims


def has_capability(claims: dict[str, Any], capability: str) -> bool:
    capabilities = claims.get("capabilities", [])
    return claims["role"] == "administrator" or (
        isinstance(capabilities, list) and capability in capabilities
    )


def require_capability(capability: str, claims: dict[str, Any] = Depends(current_claims)) -> dict[str, Any]:
    if not has_capability(claims, capability):
        raise HTTPException(status_code=403, detail="Insufficient capability")
    return claims


def validate_resource_id(resource_id: str) -> str:
    value = resource_id.strip()
    if not value or len(value) > 128:
        raise HTTPException(status_code=422, detail="Resource id must contain 1 to 128 non-whitespace characters")
    return value


def find_resource(db: Session, kind: str, resource_id: str):
    resource_id = validate_resource_id(resource_id)
    statement = select(Resource).where(Resource.kind == kind, Resource.resource_id == resource_id)
    row = db.scalar(statement)
    if row is None and hasattr(db, "rows"):
        row = db.rows.get((kind, resource_id))
    return row


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/wp-json/wp/v2/posts")
@app.get("/wp-json/wp/v2/pages")
@app.get("/wp-json/wp/v2/users")
@app.get("/wp-json/wp/v2/comments")
@app.get("/wp-json/wp/v2/categories")
@app.get("/wp-json/wp/v2/tags")
@app.get("/wp-json/wp/v2/media")
@app.get("/wp-json/wp/v2/widgets")
@app.get("/wp-json/wp/v2/options")
def list_resources(request: Request, kind: str = "", db: Session = Depends(get_db)):
    kind = route_kind(request, kind)
    if kind not in RESOURCE_KINDS:
        raise HTTPException(status_code=404, detail="Unknown resource")
    rows = db.scalars(select(Resource).where(Resource.kind == kind).order_by(Resource.id)).all()
    return [row.data for row in rows]


@app.get("/wp-json/wp/v2/posts/{resource_id}")
@app.get("/wp-json/wp/v2/pages/{resource_id}")
@app.get("/wp-json/wp/v2/users/{resource_id}")
@app.get("/wp-json/wp/v2/comments/{resource_id}")
@app.get("/wp-json/wp/v2/categories/{resource_id}")
@app.get("/wp-json/wp/v2/tags/{resource_id}")
@app.get("/wp-json/wp/v2/media/{resource_id}")
@app.get("/wp-json/wp/v2/widgets/{resource_id}")
@app.get("/wp-json/wp/v2/options/{resource_id}")
def get_resource(request: Request, resource_id: str, kind: str = "", db: Session = Depends(get_db)):
    kind = route_kind(request, kind)
    if kind not in RESOURCE_KINDS:
        raise HTTPException(status_code=404, detail="Unknown resource")
    row = find_resource(db, kind, resource_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Resource not found")
    return row.data


@app.post("/wp-json/wp/v2/posts", status_code=201)
@app.post("/wp-json/wp/v2/pages", status_code=201)
@app.post("/wp-json/wp/v2/users", status_code=201)
@app.post("/wp-json/wp/v2/comments", status_code=201)
@app.post("/wp-json/wp/v2/categories", status_code=201)
@app.post("/wp-json/wp/v2/tags", status_code=201)
@app.post("/wp-json/wp/v2/media", status_code=201)
@app.post("/wp-json/wp/v2/widgets", status_code=201)
@app.post("/wp-json/wp/v2/options", status_code=201)
def create_resource(request: Request, payload: ResourceInput, kind: str = "", _: dict = Depends(require_editor), db: Session = Depends(get_db)):
    kind = route_kind(request, kind)
    if kind not in RESOURCE_KINDS:
        raise HTTPException(status_code=404, detail="Unknown resource")
    data = payload.model_dump()
    resource_id = str(data.pop("id", None) or "")
    resource_id = validate_resource_id(resource_id)
    row = Resource(kind=kind, resource_id=resource_id, data={"id": resource_id, **data})
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Resource already exists") from None
    return row.data


@app.put("/wp-json/wp/v2/posts/{resource_id}")
@app.put("/wp-json/wp/v2/pages/{resource_id}")
@app.put("/wp-json/wp/v2/users/{resource_id}")
@app.put("/wp-json/wp/v2/comments/{resource_id}")
@app.put("/wp-json/wp/v2/categories/{resource_id}")
@app.put("/wp-json/wp/v2/tags/{resource_id}")
@app.put("/wp-json/wp/v2/media/{resource_id}")
@app.put("/wp-json/wp/v2/widgets/{resource_id}")
@app.put("/wp-json/wp/v2/options/{resource_id}")
def replace_resource(request: Request, resource_id: str, payload: ResourceInput, kind: str = "", _: dict = Depends(require_editor), db: Session = Depends(get_db)):
    kind = route_kind(request, kind)
    if kind not in RESOURCE_KINDS:
        raise HTTPException(status_code=404, detail="Unknown resource")
    row = find_resource(db, kind, resource_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Resource not found")
    data = payload.model_dump()
    data.pop("id", None)
    row.data = {"id": resource_id, **data}
    db.commit()
    return row.data


@app.delete("/wp-json/wp/v2/posts/{resource_id}", status_code=204)
@app.delete("/wp-json/wp/v2/pages/{resource_id}", status_code=204)
@app.delete("/wp-json/wp/v2/users/{resource_id}", status_code=204)
@app.delete("/wp-json/wp/v2/comments/{resource_id}", status_code=204)
@app.delete("/wp-json/wp/v2/categories/{resource_id}", status_code=204)
@app.delete("/wp-json/wp/v2/tags/{resource_id}", status_code=204)
@app.delete("/wp-json/wp/v2/media/{resource_id}", status_code=204)
@app.delete("/wp-json/wp/v2/widgets/{resource_id}", status_code=204)
@app.delete("/wp-json/wp/v2/options/{resource_id}", status_code=204)
def delete_resource(request: Request, resource_id: str, kind: str = "", _: dict = Depends(require_editor), db: Session = Depends(get_db)):
    kind = route_kind(request, kind)
    if kind not in RESOURCE_KINDS:
        raise HTTPException(status_code=404, detail="Unknown resource")
    row = find_resource(db, kind, resource_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Resource not found")
    db.delete(row)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
