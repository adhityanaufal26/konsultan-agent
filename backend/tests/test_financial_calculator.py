"""Sanity tests for the deterministic financial calculator.

These are pure-Python — no LLM needed — so they run cleanly in CI.
"""

from __future__ import annotations

import pytest

from app.schemas.finance import Breakdown, RevenueModel
from app.tools.financial_calculator import (
    ProjectionInput,
    compute_break_even_month,
    compute_payback_period_months,
    compute_roi_year1_pct,
    default_ramp_curve,
    project_12_months,
)


@pytest.fixture
def coffee_shop_input() -> ProjectionInput:
    """A plausible specialty coffee shop in Jogja, ~80 jt modal."""
    investment = Breakdown(
        items={
            "alat espresso & grinder": 25_000_000,
            "furniture & renovasi": 20_000_000,
            "deposit & sewa 3 bulan": 15_000_000,
            "stok awal bahan": 8_000_000,
            "legal & perizinan": 3_000_000,
            "marketing launch": 5_000_000,
            "cadangan opex 1 bulan": 4_000_000,
        }
    )
    investment.recompute_total()

    opex = Breakdown(
        items={
            "sewa tempat": 4_000_000,
            "gaji 2 barista": 6_000_000,
            "listrik air internet": 1_500_000,
            "bahan habis pakai": 3_000_000,
            "marketing bulanan": 1_500_000,
        }
    )
    opex.recompute_total()

    revenue = RevenueModel(
        pricing_strategy="premium-casual",
        avg_ticket_idr=35_000,
        target_daily_volume=50,
        target_monthly_volume=1_500,  # 50/day * 30 days
        channels_split_pct={"offline": 80.0, "gofood/grabfood": 20.0},
    )
    return ProjectionInput(
        initial_investment=investment,
        monthly_opex=opex,
        revenue_model=revenue,
        cogs_ratio=0.35,
    )


class TestRampCurve:
    def test_length_is_twelve(self) -> None:
        assert len(default_ramp_curve()) == 12

    def test_values_are_monotonic_after_month_1(self) -> None:
        curve = default_ramp_curve()
        for i in range(1, len(curve) - 1):
            assert curve[i + 1] >= curve[i], "ramp should be non-decreasing after initial month"


class TestProject12Months:
    def test_returns_twelve_monthly_rows(self, coffee_shop_input: ProjectionInput) -> None:
        projections = project_12_months(coffee_shop_input)
        assert len(projections) == 12
        assert [p.month for p in projections] == list(range(1, 13))

    def test_cogs_respects_ratio(self, coffee_shop_input: ProjectionInput) -> None:
        projections = project_12_months(coffee_shop_input)
        # COGS should be exactly cogs_ratio * revenue (integer rounding tolerated)
        for p in projections:
            if p.revenue_idr == 0:
                assert p.cogs_idr == 0
            else:
                assert abs(p.cogs_idr - int(p.revenue_idr * 0.35)) <= 1

    def test_cumulative_is_running_sum(self, coffee_shop_input: ProjectionInput) -> None:
        projections = project_12_months(coffee_shop_input)
        running = 0
        for p in projections:
            running += p.net_profit_idr
            assert p.cumulative_net_profit_idr == running

    def test_rejects_bad_cogs_ratio(self, coffee_shop_input: ProjectionInput) -> None:
        coffee_shop_input.cogs_ratio = 1.2
        with pytest.raises(ValueError):
            project_12_months(coffee_shop_input)

    def test_rejects_wrong_ramp_length(self, coffee_shop_input: ProjectionInput) -> None:
        coffee_shop_input.ramp_up_curve = [1.0] * 6
        with pytest.raises(ValueError):
            project_12_months(coffee_shop_input)


class TestBreakEvenAndRoi:
    def test_break_even_is_reasonable(self, coffee_shop_input: ProjectionInput) -> None:
        projections = project_12_months(coffee_shop_input)
        bep = compute_break_even_month(coffee_shop_input.initial_investment, projections)
        # For an 80jt coffee shop with plausible numbers, BEP should fall in year 1-2
        # (Y1 may or may not hit depending on assumptions, but shouldn't be month 1).
        assert bep is None or bep >= 4

    def test_payback_matches_break_even(self, coffee_shop_input: ProjectionInput) -> None:
        projections = project_12_months(coffee_shop_input)
        bep = compute_break_even_month(coffee_shop_input.initial_investment, projections)
        payback = compute_payback_period_months(coffee_shop_input.initial_investment, projections)
        assert bep == payback

    def test_roi_is_a_number(self, coffee_shop_input: ProjectionInput) -> None:
        projections = project_12_months(coffee_shop_input)
        roi = compute_roi_year1_pct(coffee_shop_input.initial_investment, projections)
        assert isinstance(roi, float)

    def test_roi_zero_when_no_investment(self, coffee_shop_input: ProjectionInput) -> None:
        coffee_shop_input.initial_investment = Breakdown(items={})
        projections = project_12_months(coffee_shop_input)
        roi = compute_roi_year1_pct(coffee_shop_input.initial_investment, projections)
        assert roi == 0.0
