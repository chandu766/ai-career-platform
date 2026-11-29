import pytest


@pytest.mark.asyncio
async def test_only_admin_can_view_metrics(client, make_user, login):
    await make_user("adm@example.com", role="recruiter")  # recruiter, not admin
    tok = await login("adm@example.com")
    r = await client.get("/api/v1/admin/metrics",
                          headers={"Authorization": f"Bearer {tok['access_token']}"})
    assert r.status_code == 403


async def _bootstrap_admin(client):
    """Insert an admin directly using the overridden test session."""
    from app.core.security import hash_password
    from app.models.orm import Role, User
    from app.db import base as db_base

    async with TEST_SESSION() as s:
        u = User(email="admin@example.com", password_hash=hash_password("Passw0rd!"),
                 full_name="Admin", role=Role.ADMIN)
        s.add(u)
        await s.commit()


from app.db import base as db_base
TEST_SESSION = db_base.AsyncSessionLocal


@pytest.mark.asyncio
async def test_admin_metrics_returns_counts(client, make_user, login):
    await _bootstrap_admin(client)
    await make_user("c1@example.com", role="candidate")
    await make_user("c2@example.com", role="candidate")
    await make_user("r1@example.com", role="recruiter")
    tok = await login("admin@example.com")
    r = await client.get("/api/v1/admin/metrics",
                         headers={"Authorization": f"Bearer {tok['access_token']}"})
    assert r.status_code == 200
    data = r.json()
    assert data["users_total"] >= 4
    assert data["candidates"] >= 2
    assert data["recruiters"] >= 1
