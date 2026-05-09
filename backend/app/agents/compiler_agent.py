"""Compiler agent — merge all specialist outputs into a single BusinessPlan.

Design note: only ``executive_summary``, ``company_description`` and
``operations_plan`` are produced by the LLM here. All other sections are
passed through as-is so numerical and factual content stays consistent with
what the upstream agents produced.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.agents._llm import chat_structured
from app.logging_setup import get_logger
from app.prompts import COMPILER_SYSTEM
from app.schemas.finance import FinanceReport
from app.schemas.intake import IntakeData
from app.schemas.market import MarketReport
from app.schemas.marketing import MarketingReport
from app.schemas.plan import BusinessPlan, OperationsPlan, PlanMetadata
from app.schemas.risk import RiskReport
from app.schemas.state import CostLedger

log = get_logger(__name__)


class CompilerNarrative(BaseModel):
    """LLM-generated narrative pieces that glue the plan together."""

    executive_summary: str = Field(..., min_length=200)
    company_description: str = Field(..., min_length=100)
    operations_plan: OperationsPlan


async def run_compiler_agent(
    *,
    intake: IntakeData,
    market: MarketReport,
    marketing: MarketingReport,
    finance: FinanceReport,
    risk: RiskReport,
    ledger: CostLedger | None = None,
) -> BusinessPlan:
    """Compose the final :class:`BusinessPlan`."""
    user_prompt = (
        "Tuliskan bagian narasi business plan berdasarkan data berikut.\n\n"
        f"## Intake\n{intake.model_dump_json(indent=2)}\n\n"
        f"## Market\n{market.model_dump_json(indent=2)}\n\n"
        f"## Marketing\n{marketing.model_dump_json(indent=2)}\n\n"
        f"## Finance\n{finance.model_dump_json(indent=2)}\n\n"
        f"## Risk\n{risk.model_dump_json(indent=2)}\n\n"
        "Hasilkan: executive_summary (3-4 paragraf), company_description "
        "(1-2 paragraf), dan operations_plan (team_structure, key_processes, "
        "suppliers_or_vendors, location_strategy). JANGAN ulang detail angka, "
        "rangkum saja yang relevan."
    )
    narrative = await chat_structured(
        role="fast",
        system=COMPILER_SYSTEM,
        user=user_prompt,
        schema=CompilerNarrative,
        max_tokens=4000,
        temperature=0.4,
        ledger=ledger,
    )

    metadata = PlanMetadata(
        total_cost_usd=ledger.total_cost_usd if ledger else 0.0,
        total_input_tokens=sum(ledger.input_tokens.values()) if ledger else 0,
        total_output_tokens=sum(ledger.output_tokens.values()) if ledger else 0,
        model_usage=(
            {**ledger.input_tokens, **ledger.output_tokens} if ledger else {}
        ),
    )

    plan = BusinessPlan(
        executive_summary=narrative.executive_summary,
        company_description=narrative.company_description,
        intake=intake,
        market_analysis=market,
        marketing_strategy=marketing,
        operations_plan=narrative.operations_plan,
        financial_plan=finance,
        risk_mitigation=risk,
        metadata=metadata,
    )
    log.info(
        "compiler.done",
        total_cost_usd=round(metadata.total_cost_usd, 4),
        total_tokens=metadata.total_input_tokens + metadata.total_output_tokens,
    )
    return plan
