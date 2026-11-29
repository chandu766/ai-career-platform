"""Pytest fixtures: SQLite async + isolated app for each test."""
import asyncio
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test.sqlite")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("SECRET_KEY", "test-secret-key-32-bytes-min-padding-padding")
os.environ.setdefault("RESUME_UPLOAD_DIR", "./test_uploads")

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

# Force remap to sqlite (overwrite Settings cache if needed)
from app.core.config import get_settings

get_settings.cache_clear()  # type: ignore[attr-defined]

from app.db import base as db_base

TEST_ENGINE = create_async_engine(
    "sqlite+aiosqlite:///./test.sqlite",
    connect_args={"check_same_thread": False},
)
TEST_SESSION = async_sessionmaker(TEST_ENGINE, expire_on_commit=False, class_=AsyncSession)
db_base.engine = TEST_ENGINE
db_base.AsyncSessionLocal = TEST_SESSION


async def _override_get_db():
    async with TEST_SESSION() as s:
        try:
            yield s
            await s.commit()
        except Exception:
            await s.rollback()
            raise
        finally:
            await s.close()


@pytest_asyncio.fixture(autouse=True)
async def _reset_tables():
    """Drop + recreate all tables between tests so state doesn't leak."""
    async with TEST_ENGINE.begin() as conn:
        await conn.run_sync(db_base.Base.metadata.drop_all)
        await conn.run_sync(db_base.Base.metadata.create_all)
    yield


@pytest_asyncio.fixture
async def client():
    from app.main import app
    app.dependency_overrides[db_base.get_db] = _override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest_asyncio.fixture
async def make_user(client):
    async def _make(email, role="candidate", password="Passw0rd!"):
        r = await client.post("/api/v1/auth/register", json={
            "email": email, "password": password,
            "full_name": email.split("@")[0].title(),
            "role": role,
        })
        assert r.status_code == 201, r.text
        return r.json()
    return _make


@pytest_asyncio.fixture
async def login(client):
    async def _do(email, password="Passw0rd!"):
        r = await client.post("/api/v1/auth/login",
                              json={"email": email, "password": password})
        assert r.status_code == 200, r.text
        return r.json()
    return _do
