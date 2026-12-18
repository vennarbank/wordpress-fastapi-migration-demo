from typing import Any

import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import JSON, BigInteger, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

DATABASE_URL = "postgresql+psycopg://localhost/wordpress"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def entity_model(table_name):
    return type(table_name.title().replace("_", ""), (Base,), {
        "__tablename__": table_name,
        "id": mapped_column(BigInteger, primary_key=True, autoincrement=True),
        "data": mapped_column(JSON, nullable=False, default=dict),
    })


ENTITIES = {name: entity_model(name) for name in (
    "posts", "pages", "users", "comments", "categories", "tags", "media", "widgets", "options"
)}

app = FastAPI(title="WordPress-compatible REST API")
app.state.jwt_signing_key = None
bearer = HTTPBearer(auto_error=False)


def configure_jwt_key(key: str) -> None:
    """Configure the deployment-provided JWT key before serving requests."""
    if not isinstance(key, str) or not key:
        raise ValueError("JWT signing key must be non-empty")
    app.state.jwt_signing_key = key


def current_role(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Bearer token required")
    key = app.state.jwt_signing_key
    if not isinstance(key, str) or not key:
        raise HTTPException(503, "JWT signing key is not configured")
    try:
        claims = jwt.decode(credentials.credentials, key, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid bearer token")
    return claims.get("role")


def require_editor(role=Depends(current_role)):
    if role not in {"administrator", "editor"}:
        raise HTTPException(403, "Insufficient role")
    return role


def db_session():
    with SessionLocal() as session:
        yield session


@app.get("/health")
def health():
    return {"status": "ok"}


def install_entity_routes(name, model):
    root = f"/wp-json/wp/v2/{name}"

    @app.get(root, name=f"list_{name}")
    def list_items(db: Session = Depends(db_session)):
        return [{**row.data, "id": row.id} for row in db.scalars(select(model)).all()]

    @app.get(root + "/{item_id}", name=f"get_{name}")
    def get_item(item_id: int, db: Session = Depends(db_session)):
        row = db.get(model, item_id)
        if row is None:
            raise HTTPException(404, "Not found")
        return {**row.data, "id": row.id}

    @app.post(root, name=f"create_{name}")
    def create_item(payload: dict[str, Any], db: Session = Depends(db_session), _role=Depends(require_editor)):
        row = model(data=payload)
        db.add(row)
        db.commit()
        db.refresh(row)
        return {**row.data, "id": row.id}

    @app.put(root + "/{item_id}", name=f"update_{name}")
    def update_item(item_id: int, payload: dict[str, Any], db: Session = Depends(db_session), _role=Depends(require_editor)):
        row = db.get(model, item_id)
        if row is None:
            raise HTTPException(404, "Not found")
        row.data = payload
        db.commit()
        return {**row.data, "id": row.id}

    @app.delete(root + "/{item_id}", name=f"delete_{name}")
    def delete_item(item_id: int, db: Session = Depends(db_session), _role=Depends(require_editor)):
        row = db.get(model, item_id)
        if row is None:
            raise HTTPException(404, "Not found")
        db.delete(row)
        db.commit()
        return {"deleted": True, "id": item_id}


for entity_name, entity_class in ENTITIES.items():
    install_entity_routes(entity_name, entity_class)


@app.get("/wp-includes/class-wp-widget.php")
def get_widget_file():
    return {"file": "class-wp-widget.php"}


@app.post("/wp-includes/class-wp-widget.php")
def post_widget_file(payload: dict[str, Any]):
    return {"file": "class-wp-widget.php", "data": payload}


@app.get("/wp-includes/widgets/class-wp-widget-text.php")
def get_text_widget_file():
    return {"file": "class-wp-widget-text.php"}
