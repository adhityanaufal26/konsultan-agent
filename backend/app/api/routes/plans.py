"""Plan retrieval + PDF export endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.schemas.plan import BusinessPlan
from app.services.pdf_renderer import plan_filename, render_html, render_pdf
from app.services.session_store import SessionNotFoundError, SessionStore, get_session_store

router = APIRouter()


async def _get_plan(plan_id: str, store: SessionStore) -> BusinessPlan:
    try:
        state = await store.get(plan_id)
    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plan {plan_id} tidak ditemukan.",
        ) from exc

    if state.compiled_plan is None:
        raise HTTPException(
            status_code=status.HTTP_425_TOO_EARLY,
            detail="Plan belum selesai di-generate. Pastikan /generate sudah dijalankan.",
        )
    return state.compiled_plan


@router.get(
    "/plans/{plan_id}",
    response_model=BusinessPlan,
    summary="Get compiled business plan (JSON)",
)
async def get_plan(
    plan_id: str,
    store: SessionStore = Depends(get_session_store),
) -> BusinessPlan:
    return await _get_plan(plan_id, store)


@router.get(
    "/plans/{plan_id}/html",
    summary="Get compiled business plan (HTML preview)",
    response_class=Response,
)
async def get_plan_html(
    plan_id: str,
    store: SessionStore = Depends(get_session_store),
) -> Response:
    plan = await _get_plan(plan_id, store)
    return Response(content=render_html(plan), media_type="text/html; charset=utf-8")


@router.get(
    "/plans/{plan_id}/pdf",
    summary="Download compiled business plan as PDF",
    response_class=Response,
)
async def get_plan_pdf(
    plan_id: str,
    store: SessionStore = Depends(get_session_store),
) -> Response:
    plan = await _get_plan(plan_id, store)
    body = render_pdf(plan)
    # If WeasyPrint unavailable, the fallback is HTML — detect by magic bytes.
    is_pdf = body.startswith(b"%PDF-")
    media_type = "application/pdf" if is_pdf else "text/html; charset=utf-8"
    filename = plan_filename(plan) if is_pdf else plan_filename(plan).replace(".pdf", ".html")
    return Response(
        content=body,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
