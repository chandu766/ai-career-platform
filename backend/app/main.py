"""FastAPI app entry point."""
import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text

from app.api.v1 import admin as admin_routes
from app.api.v1 import ai as ai_routes
from app.api.v1 import applications as application_routes
from app.api.v1 import auth as auth_routes
from app.api.v1 import jobs as job_routes
from app.api.v1 import resumes as resume_routes
from app.core.config import settings
from app.core.rate_limit import limiter
from app.db.base import engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s | %(message)s")
log = logging.getLogger("app")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.project_name,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    log.info("Configured CORS origins: %r", settings.cors_origins)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept"],
    )

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content=jsonable_encoder(
                {"detail": exc.errors()},
                custom_encoder={ValueError: str},
            ),
        )
    @app.get("/healthz", tags=["meta"])
    async def healthz():
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return {"status": "ok"}
        except Exception as e:  # noqa: BLE001
            log.warning("DB healthz failed: %s", e)
            return JSONResponse({"status": "degraded", "db": str(e)}, status_code=503)

    api = settings.api_v1_prefix
    app.include_router(auth_routes.router, prefix=api)
    app.include_router(job_routes.router, prefix=api)
    app.include_router(application_routes.router, prefix=api)
    app.include_router(resume_routes.router, prefix=api)
    app.include_router(ai_routes.router, prefix=api)
    app.include_router(admin_routes.router, prefix=api)

    log.info("✅ %s ready at %s", settings.project_name, api)
    return app


app = create_app()
