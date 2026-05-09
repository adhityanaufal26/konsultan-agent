"""Finance agent output — numbers that come from the deterministic calculator."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Scenario = Literal["conservative", "realistic", "optimistic"]


class Breakdown(BaseModel):
    """Generic line-item breakdown (modal awal, opex, dll)."""

    items: dict[str, int] = Field(
        default_factory=dict,
        description="Line item name -> IDR amount",
    )
    total_idr: int = 0
    notes: str | None = None

    def recompute_total(self) -> int:
        self.total_idr = sum(self.items.values())
        return self.total_idr


class RevenueModel(BaseModel):
    pricing_strategy: str
    avg_ticket_idr: int = Field(..., gt=0)
    target_daily_volume: int = Field(..., ge=0)
    target_monthly_volume: int = Field(..., ge=0)
    channels_split_pct: dict[str, float] = Field(default_factory=dict)


class MonthlyPnL(BaseModel):
    month: int = Field(..., ge=1, le=12)
    revenue_idr: int
    cogs_idr: int
    gross_profit_idr: int
    opex_idr: int
    net_profit_idr: int
    cumulative_net_profit_idr: int


class Funding(BaseModel):
    recommendation: Literal["bootstrap", "kur", "angel", "vc", "loan"]
    rationale: str
    amount_needed_idr: int | None = None


class FinanceReport(BaseModel):
    scenario: Scenario = "realistic"
    assumptions: list[str] = Field(default_factory=list)
    initial_investment: Breakdown
    monthly_opex: Breakdown
    revenue_model: RevenueModel
    projection_12m: list[MonthlyPnL] = Field(default_factory=list)
    break_even_month: int | None = None
    payback_period_months: int | None = None
    roi_year1_pct: float | None = None
    funding_recommendation: Funding
