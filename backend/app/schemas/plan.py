"""Final compiled business plan."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.finance import FinanceReport
from app.schemas.intake import IntakeData
from app.schemas.market import MarketReport
from app.schemas.marketing import MarketingReport
from app.schemas.risk import RiskReport


class PlanMetadata(BaseModel):
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    total_cost_usd: float = 0.0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    model_usage: dict[str, int] = Field(default_factory=dict)


class OperationsPlan(BaseModel):
    """Minimal operations section derived from intake + finance."""

    team_structure: str
    key_processes: list[str] = Field(default_factory=list)
    suppliers_or_vendors: list[str] = Field(default_factory=list)
    location_strategy: str | None = None


class BusinessPlan(BaseModel):
    executive_summary: str
    company_description: str
    intake: IntakeData
    market_analysis: MarketReport
    marketing_strategy: MarketingReport
    operations_plan: OperationsPlan
    financial_plan: FinanceReport
    risk_mitigation: RiskReport
    metadata: PlanMetadata = Field(default_factory=PlanMetadata)
