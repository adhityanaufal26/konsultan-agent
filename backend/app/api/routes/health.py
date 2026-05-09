"""Health check endpoints."""

from __future__ import annotations

from fastapi import APIRouter

from app import __version__

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness probe — always returns ok if the app process is up."""
    return {"status": "ok", "version": __version__}


@router.get("/ready")
async def ready() -> dict[str, str]:
    """Readiness probe — for production, wire DB/LLM checks here."""
    # TODO: wire real checks (DB ping, Anthropic reachable) in Phase 3
    return {"status": "ready"}
