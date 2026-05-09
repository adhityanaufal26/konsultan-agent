"""In-memory session store.

Simple, thread-safe (via asyncio.Lock) dict of session_id → PlanState.
Good enough for a single-process demo / MVP. Swap out for a Postgres-backed
store (Alembic migration is already scaffolded) without changing call-sites.
"""

from __future__ import annotations

import asyncio
from uuid import uuid4

from app.schemas.state import Message, PlanState


class SessionNotFoundError(LookupError):
    pass


class SessionStore:
    """Async, in-memory session repository."""

    def __init__(self) -> None:
        self._sessions: dict[str, PlanState] = {}
        self._lock = asyncio.Lock()

    async def create(self, business_idea: str) -> PlanState:
        async with self._lock:
            sid = str(uuid4())
            state = PlanState(
                session_id=sid,
                business_idea=business_idea,
                conversation=[
                    Message(role="user", content=business_idea),
                ],
            )
            self._sessions[sid] = state
            return state

    async def get(self, session_id: str) -> PlanState:
        async with self._lock:
            state = self._sessions.get(session_id)
        if state is None:
            raise SessionNotFoundError(session_id)
        return state

    async def save(self, state: PlanState) -> None:
        async with self._lock:
            self._sessions[state.session_id] = state

    async def delete(self, session_id: str) -> None:
        async with self._lock:
            self._sessions.pop(session_id, None)

    async def exists(self, session_id: str) -> bool:
        async with self._lock:
            return session_id in self._sessions


_store = SessionStore()


def get_session_store() -> SessionStore:
    """FastAPI-friendly accessor."""
    return _store
