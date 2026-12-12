import logging

from fastapi import FastAPI

from meetmind.api.v1.endpoints.auth import router as auth_router
from meetmind.core.config import settings
from meetmind.core.exception_handlers import register_exception_handlers
from meetmind.core.logging import configure_logging


configure_logging()

logger = logging.getLogger("meetmind")

app = FastAPI(
    title=settings.APP_NAME,
    description="Backend API for the MeetMind AI meeting intelligence platform",
    version=settings.APP_VERSION,
)

register_exception_handlers(app)

app.include_router(
    auth_router,
    prefix="/api/v1",
)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    logger.info("Health check endpoint was called")

    return {
        "status": "ok",
        "service": "meetmind-api",
        "environment": settings.ENVIRONMENT,
    }