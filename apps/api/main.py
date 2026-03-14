from contextlib import asynccontextmanager
from fastapi import FastAPI
from infra.config import get_settings
from infra.logging_config import configure_logging, get_logger
from apps.api.routers import (
    jobs,
    resumes,
    preferences,
    extractions,
    scores,
    notifications,
    feedback,
    aggregate,
    exports,
)

configure_logging()
logger = get_logger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        "JobRadar API starting up",
        version=settings.app_version,
        operational_mode=settings.operational_mode,
    )
    yield
    logger.info("JobRadar API shutting down")


app = FastAPI(
    title="JobRadar API",
    version=settings.app_version,
    description="AI job intelligence platform for international students",
    lifespan=lifespan,
)

app.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
app.include_router(resumes.router, prefix="/resumes", tags=["resumes"])
app.include_router(preferences.router, prefix="/preferences", tags=["preferences"])
app.include_router(extractions.router, prefix="/jobs", tags=["extraction"])
app.include_router(scores.router, prefix="/jobs", tags=["scoring"])
app.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
app.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
app.include_router(aggregate.router, prefix="/aggregate", tags=["aggregate"])
app.include_router(exports.router, prefix="/exports", tags=["exports"])


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "jobradar-api",
        "version": settings.app_version,
        "operational_mode": settings.operational_mode,
    }
