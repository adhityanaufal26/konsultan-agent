"""Sanity tests for Pydantic schemas — validates the data contracts."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.schemas.finance import Breakdown, Funding, RevenueModel
from app.schemas.intake import IntakeData, Location, TargetMarket
from app.schemas.state import CostLedger, Message, PlanState


class TestBreakdown:
    def test_recompute_total_sums_items(self) -> None:
        b = Breakdown(items={"a": 100, "b": 200, "c": 50})
        assert b.recompute_total() == 350
        assert b.total_idr == 350

    def test_empty_breakdown_total_is_zero(self) -> None:
        b = Breakdown()
        assert b.recompute_total() == 0


class TestIntakeData:
    def test_minimum_valid_intake(self) -> None:
        data = IntakeData(
            business_category="F&B",
            product_or_service="Coffee shop specialty",
            target_market=TargetMarket(segment="mahasiswa"),
            initial_capital_idr=80_000_000,
            capital_range="50-200jt",
            business_model="B2C",
            usp_hypothesis="Biji kopi single-origin Indonesia + harga mahasiswa",
        )
        assert data.business_category == "F&B"
        assert data.initial_capital_idr == 80_000_000
        assert data.ready is False  # default

    def test_rejects_non_positive_capital(self) -> None:
        with pytest.raises(ValidationError):
            IntakeData(
                business_category="F&B",
                product_or_service="x",
                target_market=TargetMarket(segment="y"),
                initial_capital_idr=0,
                capital_range="<10jt",
                business_model="B2C",
                usp_hypothesis="z",
            )

    def test_location_optional(self) -> None:
        data = IntakeData(
            business_category="Jasa",
            product_or_service="Laundry",
            target_market=TargetMarket(segment="pekerja"),
            initial_capital_idr=25_000_000,
            capital_range="10-50jt",
            business_model="B2C",
            usp_hypothesis="Antar jemput gratis",
            location=Location(city="Bekasi", province="Jawa Barat"),
        )
        assert data.location is not None
        assert data.location.city == "Bekasi"


class TestRevenueModel:
    def test_valid_model(self) -> None:
        rm = RevenueModel(
            pricing_strategy="value-based",
            avg_ticket_idr=35_000,
            target_daily_volume=50,
            target_monthly_volume=1500,
        )
        assert rm.avg_ticket_idr == 35_000

    def test_rejects_zero_ticket(self) -> None:
        with pytest.raises(ValidationError):
            RevenueModel(
                pricing_strategy="x",
                avg_ticket_idr=0,
                target_daily_volume=10,
                target_monthly_volume=300,
            )


class TestFunding:
    def test_literal_enforced(self) -> None:
        Funding(recommendation="kur", rationale="UMKM-friendly, bunga rendah")
        with pytest.raises(ValidationError):
            Funding(recommendation="crypto", rationale="x")  # type: ignore[arg-type]


class TestCostLedger:
    def test_add_accumulates(self) -> None:
        ledger = CostLedger()
        ledger.add("claude-haiku-4", 1000, 500, 0.0012)
        ledger.add("claude-haiku-4", 500, 300, 0.0008)
        ledger.add("claude-opus-4", 2000, 1000, 0.105)

        assert ledger.input_tokens["claude-haiku-4"] == 1500
        assert ledger.output_tokens["claude-haiku-4"] == 800
        assert ledger.input_tokens["claude-opus-4"] == 2000
        assert ledger.total_cost_usd == pytest.approx(0.107, abs=1e-6)


class TestPlanState:
    def test_default_state_is_intake(self) -> None:
        state = PlanState(session_id="abc", business_idea="test idea sufficient length")
        assert state.status == "intake"
        assert state.intake_turn_count == 0
        assert state.conversation == []
        assert state.compiled_plan is None

    def test_message_append(self) -> None:
        state = PlanState(session_id="abc", business_idea="test idea")
        state.conversation.append(Message(role="user", content="hi"))
        state.conversation.append(Message(role="assistant", content="halo"))
        assert len(state.conversation) == 2
        assert state.conversation[0].role == "user"
