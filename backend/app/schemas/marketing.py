"""Marketing agent output."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Persona(BaseModel):
    name: str
    age_range: str
    occupation: str
    motivations: list[str] = Field(default_factory=list)
    objections: list[str] = Field(default_factory=list)
    preferred_channels: list[str] = Field(default_factory=list)


class ChannelStrategy(BaseModel):
    channel: str = Field(..., description="Instagram, TikTok, Shopee, GMB, dll")
    why: str
    content_examples: list[str] = Field(default_factory=list)
    budget_pct: int = Field(..., ge=0, le=100)
    kpis: list[str] = Field(default_factory=list)


class LaunchStep(BaseModel):
    phase: str = Field(..., description="e.g. Pre-launch, Launch week, Month 2")
    day_range: str
    objective: str
    tasks: list[str] = Field(default_factory=list)


class KPI(BaseModel):
    metric: str
    target: str
    time_frame: str


class MarketingReport(BaseModel):
    positioning_statement: str
    brand_voice: str
    target_personas: list[Persona] = Field(default_factory=list)
    channels: list[ChannelStrategy] = Field(default_factory=list)
    content_pillars: list[str] = Field(default_factory=list)
    launch_playbook: list[LaunchStep] = Field(default_factory=list)
    kpi_targets: list[KPI] = Field(default_factory=list)
