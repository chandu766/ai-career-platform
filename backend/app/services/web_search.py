"""External job discovery through JobDataLake API."""
from __future__ import annotations

import re
from typing import Any

import httpx

from app.core.config import settings


def _tokens(value: str) -> set[str]:
    return {
        x
        for x in re.findall(r"[a-zA-Z0-9+#.\-]{2,}", (value or "").lower())
        if x not in {"the", "and", "for", "with", "developer", "job"}
    }


async def search_web_jobs(
    query: str,
    location: str | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    if not settings.jobdatalake_api_key:
        return []

    params = {
        "q": query.strip(),
        "location": location.strip() if location else "",
        "per_page": min(max(limit, 1), 20),
        "page": 1,
        "sort_by": "posted_at:desc",
    }

    headers = {
        "Accept": "application/json",
        "X-API-Key": settings.jobdatalake_api_key,
    }

    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        response = await client.get(
            "https://api.jobdatalake.com/v1/jobs",
            params=params,
            headers=headers,
        )
        response.raise_for_status()
        data = response.json()

    wanted = _tokens(f"{query} {location or ''}")
    out: list[dict[str, Any]] = []

    for item in data.get("jobs", []):
        title = item.get("title") or "External job opportunity"
        company = item.get("company_name") or "External company"

        locations = item.get("locations") or []
        if isinstance(locations, list):
            job_location = ", ".join(
                str(x) for x in locations if x
            ) or (location or "See source")
        else:
            job_location = (
                str(locations) if locations else (location or "See source")
            )

        description = item.get("description") or ""

        skills = item.get("required_skills") or []
        if not isinstance(skills, list):
            skills = [str(skills)]

        url = item.get("url") or ""
        handle = item.get("job_handle") or item.get("id") or url

        haystack = " ".join(
            [
                title,
                company,
                job_location,
                description,
                " ".join(str(s) for s in skills),
            ]
        )

        hay = _tokens(haystack)

        score = min(
            0.98,
            0.45 + 0.55 * (
                len(wanted & hay) / max(1, len(wanted))
            ),
        )

        out.append(
            {
                "id": f"jdl-{handle}",
                "source": "web",
                "title": title,
                "company": company,
                "location": job_location,
                "description": description,
                "required_skills": skills,
                "min_experience_years": 0,
                "salary_min": item.get("salary_min_usd"),
                "salary_max": item.get("salary_max_usd"),
                "is_open": True,
                "url": url,
                "match_score": round(score, 4),
            }
        )

    return out