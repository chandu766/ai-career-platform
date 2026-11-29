# AI Career & Recruitment Platform

A production-ready, full-stack recruitment platform with AI-powered resume-job matching, skill-gap detection, candidate ranking, and AI-driven interview generation/evaluation.

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Frontend (React + Vite)                      │
│   Tailwind CSS │ Role-based Routing │ JWT Refresh Interceptor        │
└────────────────────────────────────┬────────────────────────────────┘
                                     │  REST + JWT
┌────────────────────────────────────▼────────────────────────────────┐
│                    Backend (FastAPI + Python)                        │
│  Pydantic v2 │ SQLAlchemy 2 │ Alembic │ Redis │ spaCy │ SBERT       │
│                                                                       │
│   ▸ Auth (JWT access + refresh, bcrypt)                              │
│   ▸ RBAC (Candidate / Recruiter / Admin)                             │
│   ▸ Jobs CRUD + Applications                                         │
│   ▸ Resume parsing + vector indexing                                 │
│   ▸ AI: cosine similarity matching, skill-gap, ranking               │
│   ▸ AI: interview question generation + evaluation (LLM adapter)     │
└────────────────────────────────────┬────────────────────────────────┘
                                     │
        ┌────────────────────────────┼─────────────────────────────┐
        │                            │                             │
   ┌────▼─────┐                ┌─────▼──────┐              ┌──────▼──────┐
   │PostgreSQL│                │   Redis    │              │  S3 / Local │
   │ (managed)│                │rate-limit  │              │  filesystem │
   └──────────┘                │   cache    │              │  (resumes)  │
                              └─────────────┘              └─────────────┘
```

## Roles & Capabilities

| Role | Login | Capabilities |
|---|---|---|
| Candidate | `/login` | Browse jobs, apply, upload resume, see AI match score, take AI interview, view recommendations |
| Recruiter | `/login` | Post jobs, view applicants ranked by AI, trigger AI interviews, evaluate responses |
| Admin | `/login` | Manage users, jobs, system metrics, audit logs |

## Tech Stack

**Backend:** FastAPI 0.115, Pydantic v2, SQLAlchemy 2.0, Alembic, asyncpg, Redis 5, spaCy 3.7, sentence-transformers 3, pytest, slowapi, python-multipart, PyJWT, passlib[bcrypt]
**Frontend:** React 18, Vite 5, Tailwind 3, axios, react-router-dom 6, zustand, react-hook-form, recharts
**Infra:** PostgreSQL 16, Redis 7, Docker, docker-compose, GitHub Actions, Vercel (web), Render (api + workers)

## Repo Layout

```
ai-career-platform/
├── backend/
│   ├── app/
│   │   ├── core/        # config, security, deps, rate-limit
│   │   ├── db/          # session, base
│   │   ├── models/      # SQLAlchemy models
│   │   ├── schemas/     # Pydantic v2 schemas
│   │   ├── api/v1/      # route modules
│   │   ├── services/    # business logic
│   │   └── ai/          # matching, ranking, interview, llm
│   ├── alembic/         # migrations
│   ├── tests/           # pytest
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── api/         # axios client
│   │   ├── pages/       # role pages
│   │   ├── routes/      # role gates
│   │   └── components/
│   ├── Dockerfile
│   ├── vercel.json
│   └── package.json
├── docker-compose.yml
├── .github/workflows/ci.yml
├── .env.example
└── README.md
```

## Quickstart (Local Docker)

```bash
git clone <repo> && cd ai-career-platform
cp .env.example .env             # fill SECRET_KEY, DATABASE_URL, etc.
docker compose up --build        # api on :8000, web on :5173, postgres, redis
docker compose exec api alembic upgrade head
```

Open http://localhost:5173 and register a Candidate or Recruiter account.

## Quickstart (Local Dev, no Docker)

```bash
# 1. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example .env          # adjust DATABASE_URL/REDIS_URL
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# 2. Frontend
cd ../frontend
npm install
cp ../.env.example .env          # set VITE_API_URL=http://localhost:8000/api/v1
npm run dev
```

## Environment Variables (`.env.example`)

```bash
# --- Backend ---
NODE_ENV=development
SECRET_KEY=change-me-32-bytes-min
JWT_ACCESS_TTL_MIN=15
JWT_REFRESH_TTL_DAYS=14
DATABASE_URL=postgresql+asyncpg://recruit:recruit@db:5432/recruit
REDIS_URL=redis://redis:6379/0
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
RESUME_UPLOAD_DIR=/tmp/resumes
MAX_UPLOAD_MB=8
RATE_LIMIT_PER_MIN=120
LLM_API_KEY=                       # optional, falls back to deterministic mock
LLM_MODEL=gpt-4o-mini              # or claude-3-5-haiku, etc.
LLM_PROVIDER=openai                # openai | anthropic | mock
SPACY_MODEL=en_core_web_sm
EMBED_MODEL=all-MiniLM-L6-v2

# --- Frontend ---
VITE_API_URL=http://localhost:8000/api/v1
```

## REST API (v1)

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | – | Register candidate or recruiter |
| POST | `/auth/login` | – | Get access + refresh tokens |
| POST | `/auth/refresh` | refresh | Rotate access token |
| GET | `/auth/me` | any | Current user |
| GET | `/jobs` | any | List jobs (paginated, filterable) |
| POST | `/jobs` | recruiter | Create job |
| GET | `/jobs/{id}` | any | Job details |
| PATCH | `/jobs/{id}` | recruiter (owner) | Update job |
| DELETE | `/jobs/{id}` | recruiter (owner) / admin | Close job |
| POST | `/jobs/{id}/apply` | candidate | Apply (multipart resume) |
| GET | `/jobs/{id}/applicants` | recruiter (owner) | Ranked applicants w/ AI scores |
| GET | `/applications/me` | candidate | My applications |
| POST | `/resumes/upload` | candidate | Upload + parse resume |
| GET | `/resumes/{id}` | owner | Download resume |
| POST | `/ai/match` | candidate | Match resume vs job description |
| GET | `/ai/recommendations` | candidate | Recommended jobs |
| POST | `/ai/interview/start` | candidate | Generate interview questions |
| POST | `/ai/interview/{id}/answer` | candidate | Submit + auto-evaluate answer |
| GET | `/ai/interview/{id}` | candidate/recruiter | Interview transcript |
| GET | `/admin/users` | admin | List users |
| PATCH | `/admin/users/{id}` | admin | Activate/deactivate |
| GET | `/admin/metrics` | admin | System metrics |
| GET | `/healthz` | – | Liveness |

OpenAPI docs: `http://localhost:8000/docs`

## AI Layer

* **`resume_parser`** — extract skills (taxonomy + spaCy NER), education, experience sections.
* **`matcher`** — sentence-transformers embeddings of resume + job → cosine similarity; weighted by skill overlap.
* **`skill_gap`** — diff between resume skills & required; returns missing/weak skills and learning suggestions.
* **`ranker`** — composite score: `0.5 * cosine + 0.3 * skill_overlap + 0.2 * experience_years_norm`.
* **`interview`** — LLM-generated questions (JSON schema validated); evaluation via rubric + LLM judge (or deterministic fallback).
* The LLM adapter (`llm.py`) checks `LLM_API_KEY`; if absent, uses a deterministic mock so the system runs offline.

If `sentence-transformers` model isn't pre-downloaded, the matcher falls back to a TF-IDF + cosine implementation so the system still works.

## Security

* bcrypt password hashing
* JWT access (15 min) + refresh (14 day) with rotation
* CORS allowlist from env
* Redis-backed slowapi rate limiting (default 120/min, configurable)
* Resume uploads validated: MIME whitelist (`application/pdf`, `text/plain`, `application/msword`), ≤ 8 MB, randomized stored filename
* Pydantic v2 strict validation on every input
* Alembic migrations, no DB credentials in code
* `.env.example` template — secrets only from environment

## Testing

```bash
cd backend && pytest -q
```

Covers: auth happy/sad paths, RBAC denial, job CRUD, application lifecycle, AI matching determinism, resume validation, rate limiting.

## Deployment

### Frontend → Vercel

```bash
cd frontend
vercel --prod
# env: VITE_API_URL=https://<your-api>.onrender.com/api/v1
```

### Backend → Render / Railway / AWS

```bash
# Render: render.yaml blueprint OR
# - Build: pip install -e .
# - Start: uvicorn app.main:app --host 0.0.0.0 --port $PORT
# - Add PostgreSQL + Redis add-ons, set env vars from .env.example
```

### Managed Database

Use Render PostgreSQL, Neon, Supabase, or AWS RDS. Set `DATABASE_URL` accordingly.

### CI/CD

* **`.github/workflows/ci.yml`** — installs backend, runs pytest with Postgres + Redis services, builds frontend, runs `vite build`. Caches pip + npm.
* Auto-deploy to Vercel/Render on push to `main` (configure secrets in repo settings).

## License

MIT
