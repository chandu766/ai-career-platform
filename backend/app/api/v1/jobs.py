"""Job CRUD routes."""
import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_recruiter
from app.db.base import get_db
from app.models.orm import Job, Role, User
from app.schemas.payloads import JobIn, JobOut, JobUpdate
from app.services.web_search import search_web_jobs
from app.core.config import settings

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _skills_to_str(skills: List[str]) -> str:
    return json.dumps([s.lower().strip() for s in skills if s and s.strip()])


def _skills_from_str(s: str) -> List[str]:
    try:
        return json.loads(s or "[]")
    except json.JSONDecodeError:
        return []


@router.post("", response_model=JobOut, status_code=201)
async def create_job(
    payload: JobIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_recruiter),
) -> Job:
    job = Job(
        recruiter_id=user.id,
        title=payload.title.strip(),
        company=payload.company.strip(),
        location=payload.location.strip(),
        description=payload.description,
        required_skills=_skills_to_str(payload.required_skills),
        min_experience_years=payload.min_experience_years,
        salary_min=payload.salary_min,
        salary_max=payload.salary_max,
    )
    db.add(job)
    await db.flush()
    return job


@router.get("", response_model=List[JobOut])
async def list_jobs(
    db: AsyncSession = Depends(get_db),
    q: Optional[str] = None,
    location: Optional[str] = None,
    is_open: Optional[bool] = True,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> List[Job]:
    stmt = select(Job)
    if is_open is not None:
        stmt = stmt.where(Job.is_open == is_open)
    if q:
        stmt = stmt.where(Job.title.ilike(f"%{q}%"))
    if location:
        stmt = stmt.where(Job.location.ilike(f"%{location}%"))
    stmt = stmt.order_by(Job.created_at.desc()).offset(skip).limit(limit)
    return list((await db.scalars(stmt)).all())


@router.get("/search")
async def search_jobs(
    db: AsyncSession = Depends(get_db),
    q: Optional[str] = None,
    location: Optional[str] = None,
    limit: int = Query(40, ge=1, le=40),
    web: bool = True,
) -> dict:
    """Unified job discovery: recruiter jobs plus optional external web results."""
    stmt = select(Job).where(Job.is_open == True)  # noqa: E712
    if q:
        needle = f"%{q.strip()}%"
        stmt = stmt.where(
            (Job.title.ilike(needle))
            | (Job.company.ilike(needle))
            | (Job.description.ilike(needle))
        )
    if location:
        stmt = stmt.where(Job.location.ilike(f"%{location.strip()}%"))
    stmt = stmt.order_by(Job.created_at.desc()).limit(limit)
    internal = list((await db.scalars(stmt)).all())
    platform_items = []
    for job in internal:
        platform_items.append({
            "id": job.id, "source": "platform", "title": job.title,
            "company": job.company, "location": job.location,
            "description": job.description,
            "required_skills": _skills_from_str(job.required_skills),
            "min_experience_years": job.min_experience_years,
            "salary_min": job.salary_min, "salary_max": job.salary_max,
            "is_open": job.is_open,
        })

    external = []
    if web and (q or location):
        try:
            external = await search_web_jobs(q or "software", location, max(1, limit - len(platform_items)))
        except Exception:
            external = []

    return {
        "items": platform_items + external,
        "platform_count": len(platform_items),
        "web_count": len(external),
        "note": ("Web search is enabled." if settings.jobdatalake_api_key else
         "Web search is ready but no JobDataLake API key is configured; showing platform jobs only."),
    }


@router.get("/{job_id}", response_model=JobOut)
async def get_job(job_id: int, db: AsyncSession = Depends(get_db)) -> Job:
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not found")
    return job


@router.patch("/{job_id}", response_model=JobOut)
async def update_job(
    job_id: int,
    payload: JobUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_recruiter),
) -> Job:
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not found")
    if job.recruiter_id != user.id and user.role is not Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You don't own this job")
    data = payload.model_dump(exclude_unset=True)
    if "required_skills" in data:
        job.required_skills = _skills_to_str(data.pop("required_skills"))
    for k, v in data.items():
        setattr(job, k, v)
    await db.flush()
    return job


@router.delete("/{job_id}", status_code=204)
async def delete_job(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_recruiter),
):
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not found")
    if job.recruiter_id != user.id and user.role is not Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not the job owner")
    job.is_open = False
    await db.flush()
    return None
