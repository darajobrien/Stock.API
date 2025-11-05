from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.dependencies import get_http_client
from app.routers import insights, stocks


@asynccontextmanager
async def lifespan(app: FastAPI):  # type: ignore[override]
    http_client = get_http_client()
    try:
        yield
    finally:
        await http_client.aclose()


def create_application() -> FastAPI:
    settings = get_settings()
    application = FastAPI(title=settings.app_name, lifespan=lifespan)
    application.include_router(stocks.router)
    application.include_router(insights.router)
    return application


app = create_application()
