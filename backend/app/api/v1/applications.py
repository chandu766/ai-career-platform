"""Application routes: apply, list mine, recruiter applicants, status updates."""
import json
import os
import secrets
from pathlib import Path
from typing import List, Optional

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.matcher import embed_pair
from app.ai.resume_parser import parse_resume
from app.ai.skill_gap import composite_score, detect_skill_gap, learning_suggestions
from app.core.config import settings
from app.core.deps import (
    get_current_user,
    require_admin,
    require_candidate,
    require_recruiter,
)
from app.db.base import get_db
from app.models.orm import (
    Application,
    ApplicationStatus,
    Job,
    Resume,
    Role,
    User,
)
from app.schemas.payloads import ApplicationOut, ApplicationStatusUpdate

router = APIRouter(tags=["applications"])

ALLOWED_MIME = {
    "application/pdf",
    "text/plain",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
ALLOWED_EXT = {".pdf", ".txt", ".doc", ".docx"}


def _save_upload(file: UploadFile) -> tuple[Path, int, str]:
    if file.content_type not in ALLOWED_MIME:
        raise HTTPException(415, f"Unsupported content type: {file.content_type}")
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(415, f"Unsupported file extension: {ext}")
    raw = file.file.read()
    size_mb = len(raw) / (1024 * 1024)
    if size_mb > settings.max_upload_mb:
        raise HTTPException(413, f"File exceeds {settings.max_upload_mb} MB limit")
    store_name = f"{secrets.token_urlsafe(16)}{ext}"
    target = settings.upload_dir / store_name
    target.write_bytes(raw)
    return target, len(raw), file.content_type or "application/octet-stream"


def _to_out(app_obj: Application, job_is_open: bool = True) -> ApplicationOut:
    return ApplicationOut(
        id=app_obj.id,
        job_id=app_obj.job_id,
        candidate_id=app_obj.candidate_id,
        resume_id=app_obj.resume_id,
        status=app_obj.status,
        match_score=app_obj.match_score,
        match_breakdown=json.loads(app_obj.match_breakdown or "{}"),
        skill_gap=json.loads(app_obj.skill_gap or "{}"),
        cover_letter=app_obj.cover_letter,
        applied_at=app_obj.applied_at,
        job_is_open=job_is_open,
    )


@router.post("/jobs/{job_id}/apply", response_model=ApplicationOut, status_code=201)
async def apply_to_job(
    job_id: int,
    cover_letter: str = Form("", max_length=4000),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_candidate),
):
    job = await db.get(Job, job_id)
    if not job or not job.is_open:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not open")

    existing = await db.scalar(
        select(Application).where(
            Application.job_id == job_id, Application.candidate_id == user.id
        )
    )
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "You already applied")

    resume_obj: Optional[Resume] = None
    if file is not None:
        try:
            target, _size, mime = _save_upload(file)
        except HTTPException:
            raise
        raw = target.read_bytes()
        text, skills, years = parse_resume(file.filename or "resume.pdf", mime, raw)
        resume_obj = Resume(
            user_id=user.id,
            file_path=str(target),
            original_filename=file.filename or "resume.pdf",
            mime_type=mime,
            extracted_text=text,
            skills=json.dumps(skills),
            experience_years=years,
        )
        db.add(resume_obj)
        await db.flush()

    # AI match
    req_skills = json.loads(job.required_skills or "[]")
    resume_skills = json.loads(resume_obj.skills) if resume_obj else []
    resume_text = resume_obj.extracted_text if resume_obj else ""
    cosine, _model_used = embed_pair(resume_text, job.description)
    gap = detect_skill_gap(resume_skills, req_skills)
    comp = composite_score(
        cosine, gap["coverage"], resume_obj.experience_years if resume_obj else 0.0, job.min_experience_years
    )

    app = Application(
        job_id=job_id,
        candidate_id=user.id,
        resume_id=resume_obj.id if resume_obj else None,
        cover_letter=cover_letter,
        match_score=comp["score"],
        match_breakdown=json.dumps({**comp, "skill_gap": {**gap, "suggestions": learning_suggestions(gap["missing_skills"])}}),
        skill_gap=json.dumps({"missing": gap["missing_skills"], "matched": gap["matched_skills"]}),
    )
    db.add(app)
    await db.flush()
    return _to_out(app)


@router.get("/applications/me", response_model=List[ApplicationOut])
async def my_applications(
    db: AsyncSession = Depends(get_db), user: User = Depends(require_candidate)
):
    apps = list(
        (
            await db.scalars(
                select(Application)
                .where(Application.candidate_id == user.id)
                .order_by(Application.applied_at.desc())
            )
        ).all()
    )
    return [
    _to_out(a, (await db.get(Job, a.job_id)).is_open)
    for a in apps
]


@router.get("/jobs/{job_id}/applicants", response_model=List[ApplicationOut])
async def list_applicants(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_recruiter),
):
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not found")
    if job.recruiter_id != user.id and user.role is not Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not the job owner")
    apps = list(
        (
            await db.scalars(
                select(Application)
                .where(Application.job_id == job_id)
                .order_by(Application.match_score.desc())
            )
        ).all()
    )
    return [_to_out(a) for a in apps]

@router.get("/applications/{app_id}/resume")
async def get_application_resume(
    app_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_recruiter),
):
    app_obj = await db.get(Application, app_id)

    if not app_obj:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Application not found",
        )

    job = await db.get(Job, app_obj.job_id)

    if not job:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Job not found",
        )

    if job.recruiter_id != user.id and user.role is not Role.ADMIN:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Not the job owner",
        )

    if not app_obj.resume_id:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "No resume attached to this application",
        )

    resume = await db.get(Resume, app_obj.resume_id)

    if not resume:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Resume not found",
        )

    file_path = Path(resume.file_path)

    if not file_path.exists():
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Resume file is missing",
        )

    return FileResponse(
        path=file_path,
        media_type=resume.mime_type,
        filename=resume.original_filename,
        content_disposition_type="inline",
    )



@router.patch("/applications/{app_id}/status", response_model=ApplicationOut)
async def update_status(
    app_id: int,
    payload: ApplicationStatusUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_recruiter),
):
    app_obj = await db.get(Application, app_id)
    if not app_obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    job = await db.get(Job, app_obj.job_id)
    if not job:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not found")
    if job.recruiter_id != user.id and user.role is not Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not the job owner")
    app_obj.status = payload.status
    await db.flush()
    return _to_out(app_obj)
