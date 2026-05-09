"""FastAPI application entry point."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.config import get_settings
from app.logging_setup import configure_logging, get_logger

configure_logging()
log = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    log.info("app.starting", env=settings.app_env, version=__version__)
    # Place for: DB engine init, LangGraph checkpointer warmup, etc.
    yield
    log.info("app.stopping")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="PlanMate AI",
        version=__version__,
        description=(
            "Multi-agent AI business plan generator for Indonesian UMKM. "
            "Powered by LangGraph + Claude."
        ),
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers (registered in Phase 3)
    try:
        from app.api.routes import health, plans, sessions

        app.include_router(health.router, tags=["health"])
        app.include_router(sessions.router, prefix="/api", tags=["sessions"])
        app.include_router(plans.router, prefix="/api", tags=["plans"])
    except ImportError:
        # Routes not yet implemented — scaffold still boots
        log.warning("routes.partial", msg="some routers not yet available")

    return app


app = create_app()


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    return {
        "service": "planmate-ai",
        "version": __version__,
        "docs": "/docs",
    }
