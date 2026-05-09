"""Intake agent output — structured business idea data."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

CapitalRange = Literal["<10jt", "10-50jt", "50-200jt", "200jt-1M", ">1M"]
BusinessModel = Literal["B2C", "B2B", "B2B2C", "C2C"]
Channel = Literal[
    "offline",
    "online-marketplace",
    "social-media",
    "own-website",
    "distributor",
]


class Location(BaseModel):
    city: str
    province: str | None = None
    specific_area: str | None = Field(
        default=None,
        description="e.g. 'sekitar UGM', 'Mall Ambarukmo'",
    )


class TargetMarket(BaseModel):
    segment: str = Field(..., description="e.g. mahasiswa, ibu rumah tangga, UMKM")
    age_range: str | None = None
    income_level: Literal["low", "mid-low", "mid", "mid-high", "high"] | None = None
    psychographic: str | None = None


class IntakeData(BaseModel):
    """Complete context collected before kicking off the research agents."""

    business_category: str = Field(..., description="F&B, Jasa, Retail, Digital, etc")
    product_or_service: str
    target_market: TargetMarket
    initial_capital_idr: int = Field(..., gt=0)
    capital_range: CapitalRange
    business_model: BusinessModel
    channels: list[Channel] = Field(default_factory=list)
    known_competitors: list[str] = Field(default_factory=list)
    usp_hypothesis: str
    location: Location | None = None
    team_size: int | None = None

    ready: bool = False
    missing_fields: list[str] = Field(default_factory=list)
    notes: str | None = None
