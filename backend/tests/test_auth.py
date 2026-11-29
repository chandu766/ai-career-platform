import pytest


@pytest.mark.asyncio
async def test_register_and_login(client, make_user, login):
    await make_user("alice@example.com", role="candidate")
    r = await login("alice@example.com")
    assert r["access_token"]
    assert r["refresh_token"]


@pytest.mark.asyncio
async def test_weak_password_rejected(client):
    r = await client.post("/api/v1/auth/register", json={
        "email": "bob@example.com", "password": "password",
        "full_name": "Bob", "role": "candidate",
    })
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_duplicate_email_rejected(client, make_user):
    await make_user("dup@example.com")
    r = await client.post("/api/v1/auth/register", json={
        "email": "dup@example.com", "password": "Passw0rd!",
        "full_name": "Dup", "role": "candidate",
    })
    assert r.status_code == 409


@pytest.mark.asyncio
async def test_refresh_token_rotation(client, make_user, login):
    await make_user("carol@example.com")
    tokens = await login("carol@example.com")
    r = await client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 200
    data = r.json()
    assert data["refresh_token"] != tokens["refresh_token"]
    # old refresh should now be rejected
    r2 = await client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r2.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_auth(client, make_user, login):
    await make_user("dave@example.com")
    tokens = await login("dave@example.com")
    r = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert r.status_code == 200
    assert r.json()["email"] == "dave@example.com"
    r2 = await client.get("/api/v1/auth/me")
    assert r2.status_code == 401
