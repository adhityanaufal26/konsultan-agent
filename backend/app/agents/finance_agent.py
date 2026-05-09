"""Finance agent — LLM proposes assumptions, Python calculates numbers.

Important split of concerns:
- The LLM is in charge of the *narrative* (assumptions, investment breakdown,
  opex, revenue model, funding recommendation).
- The deterministic :mod:`app.tools.financial_calculator` is in charge of the
  *numbers* (monthly P&L, break-even, payback, ROI).

This prevents the model from hallucinating numerically inconsistent projections.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.agents._llm import chat_structured
from app.logging_setup import get_logger
from app.prompts import FINANCE_SYSTEM
from app.schemas.finance import Breakdown, FinanceReport, Funding, RevenueModel
from app.schemas.intake import IntakeData
from app.schemas.state import CostLedger
from app.tools.financial_calculator import (
    ProjectionInput,
    compute_break_even_month,
    compute_payback_period_months,
    compute_roi_year1_pct,
    project_12_months,
)

log = get_logger(__name__)


class FinanceAssumptions(BaseModel):
    """LLM-produced assumptions. Projection numbers are computed by Python, not by the model."""

    scenario: str = "realistic"
    assumptions: list[str] = Field(default_factory=list)
    initial_investment: Breakdown
    monthly_opex: Breakdown
    revenue_model: RevenueModel
    cogs_ratio: float = Field(default=0.4, ge=0.0, lt=1.0)
    funding_recommendation: Funding


async def run_finance_agent(
    intake: IntakeData,
    ledger: CostLedger | None = None,
) -> FinanceReport:
    """Ask the LLM for assumptions, then compute the projection deterministically."""
    user_prompt = (
        f"Profil bisnis:\n{intake.model_dump_json(indent=2)}\n\n"
        "Usulkan asumsi keuangan yang realistis untuk bisnis ini. "
        "Breakdown angka dalam IDR. Pastikan total_idr cocok dengan penjumlahan item. "
        "Jangan hitung proyeksi 12 bulan atau BEP — itu dihitung otomatis oleh kalkulator."
    )

    plan = await chat_structured(
        role="generation",
        system=FINANCE_SYSTEM,
        user=user_prompt,
        schema=FinanceAssumptions,
        max_tokens=4000,
        temperature=0.3,
        ledger=ledger,
    )

    # Keep totals consistent with item sums (defensive — LLMs sometimes forget).
    plan.initial_investment.recompute_total()
    plan.monthly_opex.recompute_total()

    # Run deterministic projection.
    projections = project_12_months(
        ProjectionInput(
            initial_investment=plan.initial_investment,
            monthly_opex=plan.monthly_opex,
            revenue_model=plan.revenue_model,
            cogs_ratio=plan.cogs_ratio,
        )
    )
    bep = compute_break_even_month(plan.initial_investment, projections)
    payback = compute_payback_period_months(plan.initial_investment, projections)
    roi = compute_roi_year1_pct(plan.initial_investment, projections)

    log.info(
        "finance.done",
        investment=plan.initial_investment.total_idr,
        opex=plan.monthly_opex.total_idr,
        bep=bep,
        roi_pct=roi,
    )

    return FinanceReport(
        scenario=plan.scenario,  # type: ignore[arg-type]
        assumptions=plan.assumptions,
        initial_investment=plan.initial_investment,
        monthly_opex=plan.monthly_opex,
        revenue_model=plan.revenue_model,
        projection_12m=projections,
        break_even_month=bep,
        payback_period_months=payback,
        roi_year1_pct=roi,
        funding_recommendation=plan.funding_recommendation,
    )
