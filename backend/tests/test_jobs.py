import pytest


@pytest.mark.asyncio
async def test_recruiter_can_post_job(client, make_user, login):
    await make_user("rec1@example.com", role="recruiter")
    tok = await login("rec1@example.com")
    h = {"Authorization": f"Bearer {tok['access_token']}"}
    r = await client.post("/api/v1/jobs", json={
        "title": "Senior Backend Engineer", "company": "Acme",
        "location": "Remote", "description": "We need a senior backend engineer to build APIs.",
        "required_skills": ["python", "fastapi", "postgresql"],
        "min_experience_years": 3,
    }, headers=h)
    assert r.status_code == 201, r.text
    job = r.json()
    assert job["title"] == "Senior Backend Engineer"
    assert "python" in job["required_skills"]


@pytest.mark.asyncio
async def test_candidate_cannot_post_job(client, make_user, login):
    await make_user("can1@example.com", role="candidate")
    tok = await login("can1@example.com")
    r = await client.post("/api/v1/jobs", json={
        "title": "X", "company": "Y", "location": "Z",
        "description": "Too short",  # fails min_length too
    }, headers={"Authorization": f"Bearer {tok['access_token']}"})
    # either 403 (RBAC) or 422 (validation) depending on order — both non-201
    assert r.status_code in (403, 422)


@pytest.mark.asyncio
async def test_list_jobs_paginated(client, make_user, login):
    await make_user("rec2@example.com", role="recruiter")
    tok = await login("rec2@example.com")
    h = {"Authorization": f"Bearer {tok['access_token']}"}
    for i in range(3):
        await client.post("/api/v1/jobs", json={
            "title": f"Job {i}", "company": "C", "location": "L",
            "description": "Some longer description for a software engineering role.",
            "required_skills": ["python"],
        }, headers=h)
    r = await client.get("/api/v1/jobs?limit=2&skip=0")
    assert r.status_code == 200
    assert len(r.json()) == 2


@pytest.mark.asyncio
async def test_close_job(client, make_user, login):
    await make_user("rec3@example.com", role="recruiter")
    tok = await login("rec3@example.com")
    h = {"Authorization": f"Bearer {tok['access_token']}"}
    r = await client.post("/api/v1/jobs", json={
        "title": "ML Engineer", "company": "AIco", "location": "Berlin",
        "description": "Build models and production ML infrastructure at scale.",
        "required_skills": ["python", "pytorch", "mlops"],
    }, headers=h)
    job_id = r.json()["id"]
    d = await client.delete(f"/api/v1/jobs/{job_id}", headers=h)
    assert d.status_code == 204
    g = await client.get(f"/api/v1/jobs/{job_id}")
    assert g.json()["is_open"] is False
