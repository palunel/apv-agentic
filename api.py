import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sentry_sdk.types import Log, Hint
from typing import Optional

from src.config import get_settings
from src.health import health_router
from src.routers import reports_router

settings = get_settings()

stage = settings.stage.lower()


release_version = get_settings().release_version
sentry_dsn = get_settings().sentry_dsn
environment = get_settings().environment


def before_log(log: Log, _hint: Hint) -> Optional[Log]:
    if "/health" in log["body"]:
        return None
    return log


sentry_sdk.init(
    dsn=sentry_dsn,
    send_default_pii=True,
    enable_logs=True,
    max_breadcrumbs=50,
    release=release_version,
    environment=environment,
    traces_sample_rate=1.0,
    profile_session_sample_rate=1.0,
    profile_lifecycle="trace",
    before_send_log=before_log
)

app = FastAPI(
    title="AUTOPV Reports Service API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "HEAD", "POST"],
    allow_headers=["*"],
)

app.include_router(reports_router)
app.include_router(health_router)