import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext

# No source-controlled signing key: deployments must inject a managed key through
# application configuration before enabling token issuance or verification.
JWT_KEY: str | None = os.environ.get("JWT_KEY") or None
JWT_ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(minutes=30)
PASSWORDS = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return PASSWORDS.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return PASSWORDS.verify(password, hashed)


def create_token(subject: str, role: str) -> str:
    if not JWT_KEY:
        raise RuntimeError("JWT signing key is not configured")
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": subject, "role": role, "iat": now, "exp": now + TOKEN_LIFETIME},
        JWT_KEY,
        algorithm=JWT_ALGORITHM,
    )


def decode_token(token: str) -> dict:
    if not JWT_KEY:
        raise RuntimeError("JWT signing key is not configured")
    return jwt.decode(token, JWT_KEY, algorithms=[JWT_ALGORITHM])


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or missing bearer token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    try:
        claims = decode_token(credentials.credentials)
        if not isinstance(claims.get("sub"), str) or claims.get("role") not in {"subscriber", "editor", "administrator"}:
            raise unauthorized
        return claims
    except (jwt.InvalidTokenError, TypeError, RuntimeError):
        raise unauthorized


def require_role(*roles: str):
    def check(user: dict = Depends(current_user)) -> dict:
        if user["role"] not in roles:
            raise HTTPException(status_code=403, detail="Insufficient role")
        return user
    return check
