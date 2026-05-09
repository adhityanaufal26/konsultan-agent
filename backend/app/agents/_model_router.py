"""Cost-aware model routing + pricing.

Each agent declares a role (`reasoning` / `generation` / `fast`) and the router
picks the appropriate Claude tier from settings. Prices below are approximate
per-million-token costs; update when Anthropic pricing changes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from app.config import get_settings

AgentRole = Literal["reasoning", "generation", "fast"]


@dataclass(frozen=True)
class ModelPricing:
    """USD per 1M tokens (approximate)."""

    input_per_mtok: float
    output_per_mtok: float


# Updated for Claude 4 family (check https://www.anthropic.com/pricing for current rates)
PRICING: dict[str, ModelPricing] = {
    "claude-opus-4-20250514": ModelPricing(input_per_mtok=15.0, output_per_mtok=75.0),
    "claude-sonnet-4-20250514": ModelPricing(input_per_mtok=3.0, output_per_mtok=15.0),
    "claude-haiku-4-20250514": ModelPricing(input_per_mtok=0.80, output_per_mtok=4.0),
    # Safe fallback if haiku-4 ID shifts:
    "claude-3-5-haiku-20241022": ModelPricing(input_per_mtok=0.80, output_per_mtok=4.0),
}


def select_model(role: AgentRole) -> str:
    """Pick a Claude model based on agent role."""
    settings = get_settings()
    match role:
        case "reasoning":
            return settings.model_reasoning
        case "generation":
            return settings.model_generation
        case "fast":
            return settings.model_fast


def compute_cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Compute USD cost for a completed call. Returns 0.0 for unknown models."""
    pricing = PRICING.get(model)
    if pricing is None:
        return 0.0
    return (
        input_tokens * pricing.input_per_mtok / 1_000_000
        + output_tokens * pricing.output_per_mtok / 1_000_000
    )
