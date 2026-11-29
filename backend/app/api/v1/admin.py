"""Admin routes: users and metrics."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_admin
from app.db.base import get_db
from app.models.orm import Application, Job, Role, User
from app.schemas.payloads import MetricsOut, UserAdminUpdate, UserOut

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=List[UserOut])
async def list_users(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
    role: Role | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    stmt = select(User)
    if role is not None:
        stmt = stmt.where(User.role == role)
    stmt = stmt.order_by(User.created_at.desc()).offset(skip).limit(limit)
    return list((await db.scalars(stmt)).all())


@router.patch("/users/{user_id}", response_model=UserOut)
async def update_user(
    user_id: int,
    payload: UserAdminUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    u = await db.get(User, user_id)
    if not u:
        raise HTTPException(404, "User not found")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(u, k, v)
    await db.flush()
    return u


@router.get("/metrics", response_model=MetricsOut)
async def metrics(
    db: AsyncSession = Depends(get_db), _admin: User = Depends(require_admin)
):
    total_users = await db.scalar(select(func.count(User.id))) or 0
    candidates = await db.scalar(select(func.count(User.id)).where(User.role == Role.CANDIDATE)) or 0
    recruiters = await db.scalar(select(func.count(User.id)).where(User.role == Role.RECRUITER)) or 0
    total_jobs = await db.scalar(select(func.count(Job.id))) or 0
    open_jobs = await db.scalar(select(func.count(Job.id)).where(Job.is_open == True)) or 0  # noqa: E712
    total_apps = await db.scalar(select(func.count(Application.id))) or 0
    return MetricsOut(
        users_total=total_users,
        candidates=candidates,
        recruiters=recruiters,
        jobs_total=total_jobs,
        open_jobs=open_jobs,
        applications_total=total_apps,
    )
