"""Risk agent output."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Likelihood = Literal["low", "medium", "high"]
Impact = Literal["low", "medium", "high", "critical"]
RiskCategory = Literal["regulatory", "financial", "operational", "market", "reputational"]


class Risk(BaseModel):
    title: str
    category: RiskCategory
    description: str
    likelihood: Likelihood
    impact: Impact
    mitigation: str
    early_warning_signals: list[str] = Field(default_factory=list)


class Regulation(BaseModel):
    name: str = Field(..., description="e.g. 'NIB via OSS', 'PIRT', 'BPOM'")
    authority: str
    description: str
    mandatory: bool = True
    estimated_cost_idr: int | None = None
    estimated_time_days: int | None = None


class Deadline(BaseModel):
    requirement: str
    due_by: str = Field(..., description="e.g. 'sebelum soft-launch', 'max 6 bulan'")


class RiskReport(BaseModel):
    risks: list[Risk] = Field(default_factory=list)
    regulatory_requirements: list[Regulation] = Field(default_factory=list)
    compliance_timeline: list[Deadline] = Field(default_factory=list)
    red_flags: list[str] = Field(default_factory=list)
    exit_scenarios: list[str] = Field(default_factory=list)
