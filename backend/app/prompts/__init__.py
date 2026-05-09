"""System prompts for each specialist agent (Bahasa Indonesia first).

Each prompt is kept short, role-specific, and emphasises:
- Output format discipline (JSON only for structured agents)
- Indonesian UMKM context (regulations, currencies, channels)
- Reasoning transparency (cite sources, declare assumptions)
"""

from app.prompts.agent_prompts import (
    COMPILER_SYSTEM,
    FINANCE_SYSTEM,
    INTAKE_SYSTEM,
    MARKET_SYSTEM,
    MARKETING_SYSTEM,
    RISK_SYSTEM,
)

__all__ = [
    "INTAKE_SYSTEM",
    "MARKET_SYSTEM",
    "FINANCE_SYSTEM",
    "MARKETING_SYSTEM",
    "RISK_SYSTEM",
    "COMPILER_SYSTEM",
]
