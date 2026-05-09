"""LangGraph shared state."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.finance import FinanceReport
from app.schemas.intake import IntakeData
from app.schemas.market import MarketReport
from app.schemas.marketing import MarketingReport
from app.schemas.plan import BusinessPlan
from app.schemas.risk import RiskReport


class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CostLedger(BaseModel):
    """Token + cost accounting per model."""

    input_tokens: dict[str, int] = Field(default_factory=dict)
    output_tokens: dict[str, int] = Field(default_factory=dict)
    total_cost_usd: float = 0.0

    def add(self, model: str, input_tokens: int, output_tokens: int, cost_usd: float) -> None:
        self.input_tokens[model] = self.input_tokens.get(model, 0) + input_tokens
        self.output_tokens[model] = self.output_tokens.get(model, 0) + output_tokens
        self.total_cost_usd += cost_usd


Status = Literal[
    "intake",
    "orchestrating",
    "researching",
    "compiling",
    "done",
    "error",
]


class PlanState(BaseModel):
    """Shared state passed through the LangGraph workflow."""

    session_id: str
    business_idea: str
    conversation: list[Message] = Field(default_factory=list)

    intake_data: IntakeData | None = None
    market_analysis: MarketReport | None = None
    finance_projection: FinanceReport | None = None
    marketing_strategy: MarketingReport | None = None
    risk_assessment: RiskReport | None = None
    compiled_plan: BusinessPlan | None = None

    status: Status = "intake"
    intake_turn_count: int = 0
    errors: list[str] = Field(default_factory=list)
    cost_usage: CostLedger = Field(default_factory=CostLedger)

    # Allow arbitrary updates from LangGraph reducer
    model_config = {"arbitrary_types_allowed": True}
