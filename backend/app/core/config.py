"""Application settings loaded from environment."""
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", case_sensitive=False, extra="ignore"
    )

    # General
    node_env: str = "development"
    secret_key: str = "dev-secret-key-change-me-please-32bytes-min!!"
    api_v1_prefix: str = "/api/v1"
    project_name: str = "AI Career & Recruitment Platform"

    # JWT
    jwt_access_ttl_min: int = 15
    jwt_refresh_ttl_days: int = 14
    jwt_algorithm: str = "HS256"

    # Database / Cache
    database_url: str = "postgresql+asyncpg://recruit:recruit@localhost:5432/recruit"
    redis_url: str = "redis://localhost:6379/0"

    # CORS
    cors_origins: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Uploads
    resume_upload_dir: str = "/tmp/resumes"
    max_upload_mb: int = 8

    # Rate limiting
    rate_limit_per_min: int = 120

    # AI / LLM
    llm_api_key: str = ""
    brave_search_api_key: str = ""
    jobdatalake_api_key: str = ""
    
    brevo_api_key: str = ""
    brevo_sender_email: str = ""
    brevo_sender_name: str = "AI Career Platform"
    
    llm_model: str = "gpt-4o-mini"
    llm_provider: str = "mock"  # openai | anthropic | mock
    spacy_model: str = "en_core_web_sm"
    embed_model: str = "all-MiniLM-L6-v2"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_cors(cls, v):
        if isinstance(v, str):
            return [o.strip() for o in v.split(",") if o.strip()]
        return v

    @field_validator("secret_key")
    @classmethod
    def secret_must_be_long(cls, v: str) -> str:
        if len(v) < 16:
            raise ValueError("SECRET_KEY must be at least 16 characters")
        return v

    @property
    def upload_dir(self) -> Path:
        p = Path(self.resume_upload_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
