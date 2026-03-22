from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import socketio

from app.core.config import settings
from app.core.database import dispose_engine
from app.core.exceptions import AppException
from app.core.kafka_client import get_kafka_producer, stop_kafka_producer
from app.core.logging_config import configure_logging, get_logger
from app.core.redis_client import close_redis, get_redis

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup and shutdown lifecycle management."""
    configure_logging(
        log_level="DEBUG" if settings.debug else "INFO",
        json_logs=settings.is_production,
    )
    logger.info("startup_begin", environment=settings.environment)

    # Warm up connections
    await get_redis()
    logger.info("redis_connected")

    try:
        await get_kafka_producer()
        logger.info("kafka_producer_ready")
    except Exception as exc:
        logger.warning("kafka_unavailable_at_startup", error=str(exc))

    logger.info("startup_complete", environment=settings.environment)
    yield

    # Graceful shutdown
    logger.info("shutdown_begin")
    await stop_kafka_producer()
    await close_redis()
    await dispose_engine()
    logger.info("shutdown_complete")


def create_application() -> FastAPI:
    app = FastAPI(
        title="AI Interviewer & Skill Assessment Platform",
        description="Production-grade AI interviewer with real-time video, audio analysis, and skill gap reporting.",
        version="1.0.0",
        docs_url="/api/docs" if not settings.is_production else None,
        redoc_url="/api/redoc" if not settings.is_production else None,
        openapi_url="/api/openapi.json" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # ── CORS ─────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Global exception handler ──────────────────────────────
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        logger.warning(
            "app_exception",
            error_code=exc.error_code,
            detail=exc.detail,
            path=request.url.path,
            method=request.method,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.error_code,
                "detail": exc.detail,
                "path": str(request.url.path),
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "unhandled_exception",
            error=str(exc),
            path=request.url.path,
            exc_info=True,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "INTERNAL_ERROR", "detail": "An unexpected error occurred."},
        )

    # ── Routers ───────────────────────────────────────────────
    from app.services.auth.routes import router as auth_router
    from app.services.candidate.routes import router as candidate_router
    from app.services.interview.routes import router as interview_router
    from app.services.assessment.routes import router as assessment_router
    from app.services.report.routes import router as report_router
    from app.services.admin.routes import router as admin_router

    app.include_router(auth_router, prefix="/api/v1/auth", tags=["Authentication"])
    app.include_router(candidate_router, prefix="/api/v1/candidates", tags=["Candidates"])
    app.include_router(interview_router, prefix="/api/v1/interviews", tags=["Interviews"])
    app.include_router(assessment_router, prefix="/api/v1/assessments", tags=["Assessments"])
    app.include_router(report_router, prefix="/api/v1/reports", tags=["Reports"])
    app.include_router(admin_router, prefix="/api/v1/admin", tags=["Admin"])

    # ── Health check ──────────────────────────────────────────
    @app.get("/health", tags=["Health"])
    async def health_check() -> dict:
        return {"status": "healthy", "environment": settings.environment}

    return app


# Create the FastAPI app
fastapi_app = create_application()

# ── Socket.IO setup ───────────────────────────────────────────
from app.streaming.socket_gateway import sio  # noqa: E402

# Mount Socket.IO as an ASGI app alongside FastAPI
app = socketio.ASGIApp(
    socketio_server=sio,
    other_asgi_app=fastapi_app,
    socketio_path="/socket.io",
)
