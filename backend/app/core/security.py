"""Security utilities: JWT, password hashing."""
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import bcrypt
from jose import jwt

from app.core.config import settings

_BCRYPT_MAX = 72  # bcrypt's hard limit


def _truncate(p: str) -> bytes:
    return p.encode("utf-8")[:_BCRYPT_MAX]


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(_truncate(plain), bcrypt.gensalt(rounds=12)).decode()


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(_truncate(plain), hashed.encode())
    except Exception:
        return False


def _now() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(subject: str | int, extra: Optional[dict] = None) -> str:
    expire = _now() + timedelta(minutes=settings.jwt_access_ttl_min)
    payload = {"sub": str(subject), "type": "access", "exp": expire, "iat": _now()}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(subject: str | int) -> tuple[str, datetime]:
    expire = _now() + timedelta(days=settings.jwt_refresh_ttl_days)
    payload = {"sub": str(subject), "type": "refresh", "exp": expire, "iat": _now()}
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)
    return token, expire


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
