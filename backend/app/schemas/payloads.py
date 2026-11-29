"""Pydantic v2 request/response schemas."""
import json
from datetime import datetime
from typing import List, Optional, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from app.models.orm import ApplicationStatus, Role


# ---- Auth ----
class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=255)
    role: Literal["candidate", "recruiter"] = "candidate"

    @field_validator("password")
    @classmethod
    def password_strength(cls, v) -> str:
        v = str(v)
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain an uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain a digit")
        return v


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshIn(BaseModel):
    refresh_token: str
    
    
class ForgotPasswordIn(BaseModel):
    email: EmailStr


class VerifyResetOTPIn(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=6, max_length=6)


class ResetPasswordIn(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=6, max_length=6)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v) -> str:
        v = str(v)
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain an uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain a digit")
        return v


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str
    role: Role
    is_active: bool
    created_at: datetime


# ---- Jobs ----
class JobIn(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    company: str = Field(min_length=2, max_length=255)
    location: str = Field(min_length=2, max_length=255)
    description: str = Field(min_length=20)
    required_skills: List[str] = Field(default_factory=list, max_length=50)
    min_experience_years: int = Field(default=0, ge=0, le=60)
    salary_min: Optional[int] = Field(default=None, ge=0)
    salary_max: Optional[int] = Field(default=None, ge=0)


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    recruiter_id: int
    title: str
    company: str
    location: str
    description: str
    required_skills: List[str] = []
    min_experience_years: int
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    is_open: bool
    created_at: datetime

    @field_validator("required_skills", mode="before")
    @classmethod
    def parse_skills(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v or "[]")
            except json.JSONDecodeError:
                return []
        return v or []


class JobUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[str]] = None
    min_experience_years: Optional[int] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    is_open: Optional[bool] = None


# ---- Applications ----
class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    job_id: int
    candidate_id: int
    resume_id: Optional[int]
    status: ApplicationStatus
    match_score: float
    match_breakdown: dict = {}
    skill_gap: dict = {}
    cover_letter: str = ""
    applied_at: datetime
    job_is_open: bool

    @field_validator("match_breakdown", "skill_gap", mode="before")
    @classmethod
    def parse_json(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v or "{}")
            except json.JSONDecodeError:
                return {}
        return v or {}


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus


# ---- AI ----
class MatchRequest(BaseModel):
    resume_id: int
    job_id: int


class InterviewStartIn(BaseModel):
    application_id: int
    num_questions: int = Field(default=5, ge=1, le=12)


class InterviewAnswerIn(BaseModel):
    question_index: int = Field(ge=0)
    answer: str = Field(min_length=1, max_length=4000)


# ---- Admin ----
class UserAdminUpdate(BaseModel):
    is_active: Optional[bool] = None
    role: Optional[Role] = None


class MetricsOut(BaseModel):
    users_total: int
    candidates: int
    recruiters: int
    jobs_total: int
    open_jobs: int
    applications_total: int
