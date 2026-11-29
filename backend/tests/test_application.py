import pytest


@pytest.mark.asyncio
async def test_apply_and_rank(client, make_user, login):
    await make_user("rec@co.com", role="recruiter")
    await make_user("can1@co.com", role="candidate")
    await make_user("can2@co.com", role="candidate")
    rec = await login("rec@co.com")
    h_rec = {"Authorization": f"Bearer {rec['access_token']}"}

    job = await client.post("/api/v1/jobs", json={
        "title": "Python Backend", "company": "PyInc", "location": "Remote",
        "description": "We are looking for a senior Python developer with FastAPI, PostgreSQL, AWS, Docker, Kubernetes, Redis experience. Build scalable microservices in a fast team.",
        "required_skills": ["python", "fastapi", "postgresql", "docker", "aws", "kubernetes"],
        "min_experience_years": 3,
    }, headers=h_rec)
    assert job.status_code == 201
    jid = job.json()["id"]

    # candidate 1 — well aligned
    cand1 = await login("can1@co.com")
    h_c1 = {"Authorization": f"Bearer {cand1['access_token']}"}
    resume_text = (
        b"Senior Python developer with 6 years of experience building FastAPI microservices, "
        b"PostgreSQL schemas, AWS deployments, Docker, Kubernetes, Redis caching and CI/CD pipelines."
    )
    r1 = await client.post(
        f"/api/v1/jobs/{jid}/apply", headers=h_c1,
        data={"cover_letter": "Excited to apply!"},
        files={"file": ("resume.txt", resume_text, "text/plain")},
    )
    assert r1.status_code == 201, r1.text
    a1 = r1.json()
    assert a1["match_score"] > 0

    # candidate 2 — less aligned
    cand2 = await login("can2@co.com")
    h_c2 = {"Authorization": f"Bearer {cand2['access_token']}"}
    resume_text2 = (
        b"Junior front-end developer with 1 year of HTML CSS and JavaScript experience. "
        b"Some React work but limited backend knowledge."
    )
    r2 = await client.post(
        f"/api/v1/jobs/{jid}/apply", headers=h_c2,
        data={"cover_letter": ""},
        files={"file": ("resume2.txt", resume_text2, "text/plain")},
    )
    assert r2.status_code == 201, r2.text

    # rank applicants — should be can1 first
    applicants = await client.get(f"/api/v1/jobs/{jid}/applicants", headers=h_rec)
    assert applicants.status_code == 200
    apps = applicants.json()
    assert len(apps) == 2
    assert apps[0]["candidate_id"] == a1["candidate_id"]
    assert apps[0]["match_score"] >= apps[1]["match_score"]


@pytest.mark.asyncio
async def test_apply_oversize_file_rejected(client, make_user, login):
    await make_user("rec2@co.com", role="recruiter")
    await make_user("can@co.com", role="candidate")
    rec = await login("rec2@co.com")
    job = await client.post("/api/v1/jobs", json={
        "title": "X", "company": "Y", "location": "L",
        "description": "Decent description with enough length to pass validation.",
    }, headers={"Authorization": f"Bearer {rec['access_token']}"})
    jid = job.json()["id"]
    cand = await login("can@co.com")
    big = b"x" * (9 * 1024 * 1024)  # > 8MB default
    r = await client.post(
        f"/api/v1/jobs/{jid}/apply",
        headers={"Authorization": f"Bearer {cand['access_token']}"},
        data={"cover_letter": ""},
        files={"file": ("big.txt", big, "text/plain")},
    )
    assert r.status_code in (413, 422)


@pytest.mark.asyncio
async def test_apply_bad_mime_rejected(client, make_user, login):
    await make_user("rec3@co.com", role="recruiter")
    await make_user("can3@co.com", role="candidate")
    rec = await login("rec3@co.com")
    job = await client.post("/api/v1/jobs", json={
        "title": "X", "company": "Y", "location": "L",
        "description": "Decent description with enough length to pass validation.",
    }, headers={"Authorization": f"Bearer {rec['access_token']}"})
    jid = job.json()["id"]
    cand = await login("can3@co.com")
    r = await client.post(
        f"/api/v1/jobs/{jid}/apply",
        headers={"Authorization": f"Bearer {cand['access_token']}"},
        data={"cover_letter": ""},
        files={"file": ("hack.zip", b"PK bogus", "application/zip")},
    )
    assert r.status_code == 415
