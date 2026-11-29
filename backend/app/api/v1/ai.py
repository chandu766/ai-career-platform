"""AI routes: match resume<->job, recommendations, interview gen + eval."""
import json
from datetime import datetime, timezone
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.llm import evaluate_answer, generate_interview
from app.ai.matcher import embed_pair
from app.ai.recommend import rank_jobs
from app.ai.skill_gap import composite_score, detect_skill_gap, learning_suggestions
from app.core.deps import (
    get_current_user,
    require_candidate,
    require_candidate_or_recruiter,
)
from app.db.base import get_db
from app.models.orm import Application, Interview, Job, Resume, User
from app.schemas.payloads import InterviewAnswerIn, InterviewStartIn, MatchRequest

router = APIRouter(prefix="/ai", tags=["ai"])


def _load_skills(s: str) -> List[str]:
    try:
        return json.loads(s or "[]")
    except Exception:
        return []


@router.post("/match")
async def match_resume_job(
    payload: MatchRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_candidate),
) -> Dict:
    resume = await db.get(Resume, payload.resume_id)
    job = await db.get(Job, payload.job_id)
    if not resume or resume.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resume not found")
    if not job:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not found")

    rskills = _load_skills(resume.skills)
    jskills = _load_skills(job.required_skills)
    cosine, model_used = embed_pair(resume.extracted_text, job.description)
    gap = detect_skill_gap(rskills, jskills)
    comp = composite_score(cosine, gap["coverage"], resume.experience_years, job.min_experience_years)
    return {
        "resume_id": resume.id,
        "job_id": job.id,
        "model": model_used,
        "score": comp["score"],
        "components": comp["components"],
        "skill_gap": gap,
        "learning_suggestions": learning_suggestions(gap["missing_skills"]),
    }


@router.get("/recommendations")
async def recommend_jobs(
    db: AsyncSession = Depends(get_db), user: User = Depends(require_candidate)
) -> Dict:
    latest_resume = await db.scalar(
        select(Resume).where(Resume.user_id == user.id).order_by(Resume.created_at.desc())
    )
    if not latest_resume:
        return {"items": [], "note": "Upload a resume first to get recommendations."}

    rskills = _load_skills(latest_resume.skills)
    jobs = list((await db.scalars(select(Job).where(Job.is_open == True))).all())  # noqa: E712
    rows = []
    for j in jobs:
        cosine, _ = embed_pair(latest_resume.extracted_text, j.description)
        gap = detect_skill_gap(rskills, _load_skills(j.required_skills))
        comp = composite_score(cosine, gap["coverage"], latest_resume.experience_years, j.min_experience_years)
        rows.append({
            "job_id": j.id,
            "title": j.title,
            "company": j.company,
            "location": j.location,
            "score": comp["score"],
            "components": comp["components"],
            "missing_skills": gap["missing_skills"],
        })
    return {"items": rank_jobs(rows), "resume_id": latest_resume.id}


@router.post("/interview/start")
async def start_interview(
    payload: InterviewStartIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_candidate),
) -> Dict:
    app_obj = await db.get(Application, payload.application_id)
    if not app_obj or app_obj.candidate_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    job = await db.get(Job, app_obj.job_id)
    qs = await generate_interview(
        title=job.title,
        required_skills=_load_skills(job.required_skills),
        n=payload.num_questions,
    )
    interview = Interview(application_id=app_obj.id, questions=json.dumps(qs))
    db.add(interview)
    await db.flush()
    return {"interview_id": interview.id, "questions": qs}


@router.post("/interview/{interview_id}/answer")
async def submit_answer(
    interview_id: int,
    payload: InterviewAnswerIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_candidate),
) -> Dict:
    interview = await db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Interview not found")
    app_obj = await db.get(Application, interview.application_id)
    if not app_obj or app_obj.candidate_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your interview")

    qs = _load_skills_safe(interview.questions)
    answers = _load_skills_safe(interview.answers)
    evals = _load_skills_safe(interview.evaluations)

    if payload.question_index >= len(qs):
        raise HTTPException(400, "Invalid question index")
    if len(answers) < len(qs):
        answers.extend([{"index": i, "answer": ""} for i in range(len(answers), len(qs))])
    if len(evals) < len(qs):
        evals.extend([None] * (len(qs) - len(evals)))

    answers[payload.question_index] = {
        "index": payload.question_index,
        "answer": payload.answer,
    }
    q = qs[payload.question_index]
    evaluation = await evaluate_answer(
        question=q["question"],
        answer=payload.answer,
        rubric=q.get("rubric", ["clarity", "depth", "relevance"]),
    )
    evals[payload.question_index] = evaluation

    # recompute overall
    scores = [e["overall"] for e in evals if e]
    interview.overall_score = round(sum(scores) / max(1, len(scores)), 4)

    answered_all = all(a.get("answer") for a in answers)
    if answered_all:
        interview.completed = True
        interview.completed_at = datetime.now(timezone.utc)
        # also bump Application under recruiter radar
        app_obj.status = app_obj.status  # keep current

    interview.answers = json.dumps(answers)
    interview.evaluations = json.dumps(evals)
    await db.flush()
    return {
        "interview_id": interview.id,
        "question_index": payload.question_index,
        "evaluation": evaluation,
        "done": interview.completed,
        "overall_score": interview.overall_score,
    }


def _load_skills_safe(s: str):
    try:
        return json.loads(s or "[]")
    except Exception:
        return []


@router.get("/interview/{interview_id}")
async def get_interview(
    interview_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_candidate_or_recruiter),
) -> Dict:
    interview = await db.get(Interview, interview_id)
    if not interview:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Interview not found")
    app_obj = await db.get(Application, interview.application_id)
    job = await db.get(Job, app_obj.job_id) if app_obj else None
    is_recruiter_owner = (
        user.role.value == "recruiter" and job is not None and job.recruiter_id == user.id
    )
    if not (user.id == app_obj.candidate_id or is_recruiter_owner or user.role.value == "admin"):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not authorized")
    return {
        "id": interview.id,
        "application_id": interview.application_id,
        "questions": _load_skills_safe(interview.questions),
        "answers": _load_skills_safe(interview.answers),
        "evaluations": _load_skills_safe(interview.evaluations),
        "overall_score": interview.overall_score,
        "completed": interview.completed,
        "completed_at": interview.completed_at.isoformat() if interview.completed_at else None,
    }
