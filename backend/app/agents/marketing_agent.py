"""Marketing agent — channel strategy + 90-day launch playbook."""

from __future__ import annotations

from app.agents._llm import chat_structured
from app.logging_setup import get_logger
from app.prompts import MARKETING_SYSTEM
from app.schemas.intake import IntakeData
from app.schemas.market import MarketReport
from app.schemas.marketing import MarketingReport
from app.schemas.state import CostLedger

log = get_logger(__name__)


async def run_marketing_agent(
    intake: IntakeData,
    market: MarketReport | None = None,
    ledger: CostLedger | None = None,
) -> MarketingReport:
    """Generate a channel-specific marketing plan tailored to intake + market."""
    market_block = market.model_dump_json(indent=2) if market else "(Belum tersedia.)"
    user_prompt = (
        f"Profil bisnis:\n{intake.model_dump_json(indent=2)}\n\n"
        f"Insight pasar (opsional, gunakan bila relevan):\n{market_block}\n\n"
        "Buat strategi marketing 90 hari. Channel harus spesifik sesuai target market. "
        "Total budget_pct di semua channel harus = 100."
    )
    report = await chat_structured(
        role="generation",
        system=MARKETING_SYSTEM,
        user=user_prompt,
        schema=MarketingReport,
        max_tokens=4000,
        temperature=0.5,
        ledger=ledger,
    )
    log.info(
        "marketing.done",
        channels=len(report.channels),
        personas=len(report.target_personas),
        launch_steps=len(report.launch_playbook),
    )
    return report
