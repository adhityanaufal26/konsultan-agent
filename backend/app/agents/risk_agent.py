"""Risk agent — regulatory + operational + financial + market + reputational risks."""

from __future__ import annotations

from app.agents._llm import chat_structured
from app.logging_setup import get_logger
from app.prompts import RISK_SYSTEM
from app.schemas.intake import IntakeData
from app.schemas.market import MarketReport
from app.schemas.risk import RiskReport
from app.schemas.state import CostLedger
from app.tools.web_search import format_results_for_prompt, web_search

log = get_logger(__name__)


async def run_risk_agent(
    intake: IntakeData,
    market: MarketReport | None = None,
    ledger: CostLedger | None = None,
) -> RiskReport:
    """Depends on market analysis (for competitive risks) when available."""
    # Grab fresh regulatory context — regulations change often.
    reg_query = f"regulasi perizinan usaha {intake.business_category} UMKM Indonesia terbaru"
    reg_results = await web_search(reg_query, max_results=4)

    market_block = market.model_dump_json(indent=2) if market else "(Tidak tersedia.)"
    user_prompt = (
        f"Profil bisnis:\n{intake.model_dump_json(indent=2)}\n\n"
        f"Insight pasar:\n{market_block}\n\n"
        f"Referensi regulasi hasil pencarian:\n{format_results_for_prompt(reg_results)}\n\n"
        "Identifikasi 6-10 risiko utama lintas kategori. Sebutkan regulasi by name. "
        "Tiap risiko harus punya mitigation konkret dan early_warning_signals."
    )
    report = await chat_structured(
        role="reasoning",
        system=RISK_SYSTEM,
        user=user_prompt,
        schema=RiskReport,
        max_tokens=5000,
        temperature=0.3,
        ledger=ledger,
    )
    log.info(
        "risk.done",
        risks=len(report.risks),
        regulations=len(report.regulatory_requirements),
        exit_scenarios=len(report.exit_scenarios),
    )
    return report
