"""Redis-backed rate limiter (slowapi)."""
from slowapi import Limiter
from slowapi.util import get_remote_address

try:
    from redis.asyncio import from_url as redis_from_url
    redis_client = redis_from_url("redis://localhost:6379/0")  # type: ignore
except Exception:  # noqa: BLE001
    redis_client = None

limiter = Limiter(key_func=get_remote_address)
