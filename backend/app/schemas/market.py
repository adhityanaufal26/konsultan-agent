"""Market research agent output."""

from __future__ import annotations

from pydantic import BaseModel, Field


class MarketSize(BaseModel):
    """Classic TAM/SAM/SOM in IDR."""

    tam_idr: int = Field(..., description="Total Addressable Market")
    sam_idr: int = Field(..., description="Serviceable Addressable Market")
    som_idr: int = Field(..., description="Serviceable Obtainable Market (realistic)")
    reasoning: str


class Segment(BaseModel):
    name: str
    description: str
    size_estimate: str
    pain_points: list[str] = Field(default_factory=list)


class Competitor(BaseModel):
    name: str
    positioning: str
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    pricing_tier: str | None = None
    source_url: str | None = None


class Trend(BaseModel):
    title: str
    description: str
    relevance: str = Field(..., description="Why this matters to the business idea")
    time_horizon: str = Field(default="1-2 years")


class Source(BaseModel):
    title: str
    url: str | None = None
    type: str = Field(default="web", description="web | rag | assumption")


class MarketReport(BaseModel):
    industry_overview: str
    market_size_estimate: MarketSize
    growth_rate_pct: float
    target_segments: list[Segment] = Field(default_factory=list)
    competitors: list[Competitor] = Field(default_factory=list)
    market_gaps: list[str] = Field(default_factory=list)
    trends: list[Trend] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)
