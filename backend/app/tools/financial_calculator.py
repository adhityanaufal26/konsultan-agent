"""Deterministic financial projections.

This module is the single source of truth for all numbers in the business plan.
The Finance agent proposes assumptions (pricing, volume, opex) and calls these
functions to get actual projections — ensuring numbers are internally
consistent and reproducible.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.schemas.finance import Breakdown, MonthlyPnL, RevenueModel


@dataclass
class ProjectionInput:
    initial_investment: Breakdown
    monthly_opex: Breakdown
    revenue_model: RevenueModel
    cogs_ratio: float = 0.40
    """COGS as a fraction of revenue (e.g. 0.40 = 40%)."""
    ramp_up_curve: list[float] | None = None
    """Month-by-month revenue multiplier vs steady-state. Defaults to typical S-curve."""


def default_ramp_curve() -> list[float]:
    """Conservative ramp-up: realistic for offline UMKM in Indonesia."""
    return [0.30, 0.45, 0.60, 0.72, 0.82, 0.90, 0.95, 1.00, 1.05, 1.08, 1.10, 1.12]


def project_12_months(inp: ProjectionInput) -> list[MonthlyPnL]:
    """Project 12 monthly P&Ls.

    Formula per month:
        revenue   = avg_ticket * target_monthly_volume * ramp[m]
        cogs      = revenue * cogs_ratio
        opex      = monthly_opex.total
        net       = revenue - cogs - opex
    """
    if inp.revenue_model.avg_ticket_idr <= 0:
        raise ValueError("avg_ticket_idr must be > 0")
    if inp.revenue_model.target_monthly_volume < 0:
        raise ValueError("target_monthly_volume cannot be negative")
    if not 0 <= inp.cogs_ratio < 1:
        raise ValueError("cogs_ratio must be in [0, 1)")

    ramp = inp.ramp_up_curve or default_ramp_curve()
    if len(ramp) != 12:
        raise ValueError("ramp_up_curve must have exactly 12 values")

    steady_revenue = inp.revenue_model.avg_ticket_idr * inp.revenue_model.target_monthly_volume
    opex = inp.monthly_opex.total_idr or sum(inp.monthly_opex.items.values())

    projections: list[MonthlyPnL] = []
    cumulative = 0
    for month in range(1, 13):
        revenue = int(steady_revenue * ramp[month - 1])
        cogs = int(revenue * inp.cogs_ratio)
        gross = revenue - cogs
        net = gross - opex
        cumulative += net
        projections.append(
            MonthlyPnL(
                month=month,
                revenue_idr=revenue,
                cogs_idr=cogs,
                gross_profit_idr=gross,
                opex_idr=opex,
                net_profit_idr=net,
                cumulative_net_profit_idr=cumulative,
            )
        )
    return projections


def compute_break_even_month(
    initial_investment: Breakdown,
    projections: list[MonthlyPnL],
) -> int | None:
    """Return the first month where cumulative net profit covers initial investment."""
    investment = initial_investment.total_idr or sum(initial_investment.items.values())
    for p in projections:
        if p.cumulative_net_profit_idr >= investment:
            return p.month
    return None


def compute_payback_period_months(
    initial_investment: Breakdown,
    projections: list[MonthlyPnL],
) -> int | None:
    """Alias for break-even (net-profit based) — kept separate for clarity."""
    return compute_break_even_month(initial_investment, projections)


def compute_roi_year1_pct(
    initial_investment: Breakdown,
    projections: list[MonthlyPnL],
) -> float:
    """ROI = (sum net profit Y1 / initial investment) * 100."""
    investment = initial_investment.total_idr or sum(initial_investment.items.values())
    if investment <= 0:
        return 0.0
    net_y1 = sum(p.net_profit_idr for p in projections)
    return round(net_y1 / investment * 100, 2)
