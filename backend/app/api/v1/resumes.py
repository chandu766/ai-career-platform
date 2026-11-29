"""Resume upload + management routes."""
import json
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.resume_parser import parse_resume
from app.core.config import settings
from app.core.deps import require_candidate
from app.db.base import get_db
from app.models.orm import Resume, User
from app.api.v1.applications import _save_upload

router = APIRouter(prefix="/resumes", tags=["resumes"])


class ResumeOut(BaseModel):
    id: int
    original_filename: str
    mime_type: str
    skills: list
    experience_years: float
    created_at: str

    class Config:
        from_attributes = True


@router.post("/upload", response_model=ResumeOut, status_code=201)
async def upload_resume(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_candidate),
) -> Resume:
    target, _size, mime = _save_upload(file)
    raw = target.read_bytes()

    text, skills, years = parse_resume(
        file.filename or "resume.pdf",
        mime,
        raw,
    )

    print("RESUME PARSER RESULT:")
    print("TEXT LENGTH:", len(text))
    print("SKILLS:", skills)
    print("EXPERIENCE:", years)

    r = Resume(
        user_id=user.id,
        file_path=str(target),
        original_filename=file.filename or "resume.pdf",
        mime_type=mime,
        extracted_text=text,
        skills=json.dumps(skills),
        experience_years=years,
    )

    db.add(r)
    await db.flush()

    return ResumeOut(
        id=r.id,
        original_filename=r.original_filename,
        mime_type=r.mime_type,
        skills=json.loads(r.skills or "[]"),
        experience_years=r.experience_years,
        created_at=r.created_at.isoformat(),
    )

@router.get("/me", response_model=List[ResumeOut])
async def my_resumes(
    db: AsyncSession = Depends(get_db), user: User = Depends(require_candidate)
):
    rows = list(
        (
            await db.scalars(
                select(Resume).where(Resume.user_id == user.id).order_by(Resume.created_at.desc())
            )
        ).all()
    )
    return [
        ResumeOut(
            id=r.id,
            original_filename=r.original_filename,
            mime_type=r.mime_type,
            skills=json.loads(r.skills or "[]"),
            experience_years=r.experience_years,
            created_at=r.created_at.isoformat(),
        )
        for r in rows
    ]


@router.get("/{resume_id}")
async def download_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_candidate),
):
    r = await db.get(Resume, resume_id)
    if not r:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resume not found")
    if r.user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your resume")
    path = Path(r.file_path)
    if not path.exists():
        raise HTTPException(410, "Resume file on disk is gone")
    return FileResponse(
        path,
        media_type=r.mime_type,
        filename=r.original_filename,
    )



@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_candidate),
):
    resume = await db.get(Resume, resume_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    if resume.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not your resume",
        )

    # Keep the resume record if an application references it.
    from app.models.orm import Application

    applications = await db.scalars(
        select(Application).where(Application.resume_id == resume.id)
    )

    if applications.first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "This resume is linked to an existing application. "
                "It cannot be deleted while that application references it."
            ),
        )

    file_path = Path(resume.file_path)

    await db.delete(resume)
    await db.flush()

    # Remove the stored file only after the database record is deleted.
    if file_path.exists():
        file_path.unlink()

    return None
