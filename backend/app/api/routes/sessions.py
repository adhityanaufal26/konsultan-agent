"""Session endpoints — real implementation wired to the intake agent + pipeline."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.agents.intake_agent import next_question
from app.graph.workflow import run_research_pipeline, step_intake_turn
from app.logging_setup import get_logger
from app.schemas.state import Message
from app.services.session_store import SessionNotFoundError, SessionStore, get_session_store

log = get_logger(__name__)
router = APIRouter()


# --------- Request / response models ---------------------------------------


class CreateSessionRequest(BaseModel):
    business_idea: str = Field(..., min_length=10, max_length=2000)


class CreateSessionResponse(BaseModel):
    session_id: str
    status: str
    next_question: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    intake_ready: bool
    turn_count: int


class GenerateResponse(BaseModel):
    session_id: str
    status: str
    plan_id: str | None = None
    cost_usd: float


# --------- Helpers ---------------------------------------------------------


async def _require_session(session_id: str, store: SessionStore):
    try:
        return await store.get(session_id)
    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} tidak ditemukan.",
        ) from exc


# --------- Routes ----------------------------------------------------------


@router.post(
    "/sessions",
    response_model=CreateSessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new planning session",
)
async def create_session(
    payload: CreateSessionRequest,
    store: SessionStore = Depends(get_session_store),
) -> CreateSessionResponse:
    """Spawn a new session and get the first intake question."""
    state = await store.create(payload.business_idea)

    first_q = await next_question(
        business_idea=state.business_idea,
        conversation=state.conversation,
        ledger=state.cost_usage,
    )
    state.conversation.append(Message(role="assistant", content=first_q))
    await store.save(state)

    log.info("session.created", session_id=state.session_id)
    return CreateSessionResponse(
        session_id=state.session_id,
        status=state.status,
        next_question=first_q,
    )


@router.post(
    "/sessions/{session_id}/chat",
    response_model=ChatResponse,
    summary="Continue the intake dialogue",
)
async def send_chat(
    session_id: str,
    payload: ChatRequest,
    store: SessionStore = Depends(get_session_store),
) -> ChatResponse:
    state = await _require_session(session_id, store)

    if state.status != "intake":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Session sudah di fase '{state.status}', tidak bisa terima chat intake lagi.",
        )

    state = await step_intake_turn(state, payload.message)
    await store.save(state)

    reply = (
        state.conversation[-1].content
        if state.conversation
        else "…"
    )
    return ChatResponse(
        session_id=session_id,
        reply=reply,
        intake_ready=(state.intake_data is not None and state.intake_data.ready),
        turn_count=state.intake_turn_count,
    )


@router.post(
    "/sessions/{session_id}/generate",
    response_model=GenerateResponse,
    status_code=status.HTTP_200_OK,
    summary="Run the multi-agent pipeline to produce the business plan",
)
async def generate_plan(
    session_id: str,
    store: SessionStore = Depends(get_session_store),
) -> GenerateResponse:
    state = await _require_session(session_id, store)

    if state.intake_data is None or not state.intake_data.ready:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Intake belum selesai. Lanjutkan /chat dulu sampai intake ready.",
        )

    log.info("session.generate.start", session_id=session_id)
    state = await run_research_pipeline(state)
    await store.save(state)

    return GenerateResponse(
        session_id=session_id,
        status=state.status,
        plan_id=session_id if state.compiled_plan else None,
        cost_usd=round(state.cost_usage.total_cost_usd, 4),
    )


@router.get(
    "/sessions/{session_id}",
    summary="Get session state (debug / resume)",
)
async def get_session(
    session_id: str,
    store: SessionStore = Depends(get_session_store),
) -> dict:
    state = await _require_session(session_id, store)
    return {
        "session_id": state.session_id,
        "status": state.status,
        "business_idea": state.business_idea,
        "conversation": [m.model_dump() for m in state.conversation],
        "intake_ready": state.intake_data.ready if state.intake_data else False,
        "has_plan": state.compiled_plan is not None,
        "cost_usd": round(state.cost_usage.total_cost_usd, 4),
    }
