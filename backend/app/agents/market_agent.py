"""Market research agent — runs web search(es) then emits a structured :class:`MarketReport`."""

from __future__ import annotations

import asyncio

from app.agents._llm import chat_structured
from app.logging_setup import get_logger
from app.prompts import MARKET_SYSTEM
from app.schemas.intake import IntakeData
from app.schemas.market import MarketReport
from app.schemas.state import CostLedger
from app.tools.web_search import format_results_for_prompt, web_search

log = get_logger(__name__)


def _build_queries(intake: IntakeData) -> list[str]:
    """Craft 3-4 targeted search queries from the intake data."""
    city = intake.location.city if intake.location else "Indonesia"
    queries = [
        f"ukuran pasar {intake.business_category} {city} 2024",
        f"kompetitor {intake.product_or_service} {city}",
        f"tren {intake.business_category} Indonesia",
    ]
    if intake.target_market.segment:
        queries.append(
            f"perilaku konsumen {intake.target_market.segment} {intake.business_category} Indonesia"
        )
    return queries


async def run_market_agent(
    intake: IntakeData,
    ledger: CostLedger | None = None,
) -> MarketReport:
    """Gather evidence via web search, then reason into a MarketReport."""
    queries = _build_queries(intake)
    log.info("market.search.start", queries=queries)

    search_batches = await asyncio.gather(
        *(web_search(q, max_results=4) for q in queries),
        return_exceptions=True,
    )

    evidence_blocks: list[str] = []
    for q, batch in zip(queries, search_batches, strict=True):
        if isinstance(batch, Exception):
            log.warning("market.search.error", query=q, error=str(batch)[:200])
            continue
        evidence_blocks.append(f"## Query: {q}\n{format_results_for_prompt(batch)}")
    evidence = "\n\n".join(evidence_blocks) or "(Tidak ada hasil pencarian.)"

    user_prompt = (
        f"Profil bisnis:\n{intake.model_dump_json(indent=2)}\n\n"
        f"Bukti dari pencarian web:\n{evidence}\n\n"
        "Analisis pasar untuk ide bisnis ini. Cite URL dari bukti untuk klaim utama. "
        "Untuk estimasi TAM/SAM/SOM, tulis reasoning langkah-per-langkah di field ``reasoning``."
    )

    report = await chat_structured(
        role="reasoning",
        system=MARKET_SYSTEM,
        user=user_prompt,
        schema=MarketReport,
        max_tokens=6000,
        temperature=0.3,
        ledger=ledger,
    )
    log.info(
        "market.done",
        competitors=len(report.competitors),
        segments=len(report.target_segments),
        sources=len(report.sources),
    )
    return report
