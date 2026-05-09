"""LangGraph workflow for the PlanMate multi-agent system.

Flow:

    intake ──(loop until ready)──┐
                                 ▼
                          orchestrator
                                 │
                   ┌─────────────┼─────────────┐
                   ▼             ▼             ▼
                market        finance       marketing    (parallel branch)
                   │
                   ▼
                 risk (depends on market context)
                   │
                   ▼
                compiler ──▶ END

For the intake phase we expose a lightweight helper
(:func:`step_intake_turn`) that the API layer calls per HTTP round-trip.
Once intake is marked ready, :func:`run_research_pipeline` runs the graph
end-to-end.
"""

from __future__ import annotations

import asyncio
from typing import Any

from langgraph.graph import END, StateGraph

from app.agents.compiler_agent import run_compiler_agent
from app.agents.finance_agent import run_finance_agent
from app.agents.intake_agent import (
    MAX_TURNS,
    extract_intake_data,
    next_question,
    should_stop_intake,
)
from app.agents.market_agent import run_market_agent
from app.agents.marketing_agent import run_marketing_agent
from app.agents.risk_agent import run_risk_agent
from app.logging_setup import get_logger
from app.schemas.state import Message, PlanState

log = get_logger(__name__)


# --------- Intake helpers (called per-turn by the API) ---------------------


async def step_intake_turn(state: PlanState, user_message: str) -> PlanState:
    """Advance the intake dialogue by one user turn.

    Append the user message → try to extract structured intake data →
    either mark ``ready`` and set status to ``orchestrating``, or produce
    the next question and append it to the conversation.
    """
    state.conversation.append(Message(role="user", content=user_message))
    state.intake_turn_count += 1

    intake_data = await extract_intake_data(
        business_idea=state.business_idea,
        conversation=state.conversation,
        ledger=state.cost_usage,
    )
    state.intake_data = intake_data

    if should_stop_intake(state.conversation, intake_data):
        state.status = "orchestrating"
        state.conversation.append(
            Message(
                role="assistant",
                content="Oke, info sudah cukup. Saya mulai analisis sekarang.",
            )
        )
        # Mark ready in case the model didn't.
        if not intake_data.ready:
            intake_data.ready = True
            intake_data.notes = (
                (intake_data.notes or "")
                + f"\n[system] Auto-ready setelah {MAX_TURNS} turn."
            )
        log.info("intake.complete", turns=state.intake_turn_count)
        return state

    question = await next_question(
        business_idea=state.business_idea,
        conversation=state.conversation,
        ledger=state.cost_usage,
    )
    state.conversation.append(Message(role="assistant", content=question))
    return state


# --------- Research pipeline graph -----------------------------------------


async def _node_parallel_research(state: PlanState) -> dict[str, Any]:
    """Run market + finance + marketing in parallel (asyncio.gather)."""
    if state.intake_data is None:
        raise RuntimeError("intake_data must be set before orchestrating")

    state.status = "researching"
    log.info("graph.research.start", session_id=state.session_id)

    market, finance, marketing = await asyncio.gather(
        run_market_agent(state.intake_data, ledger=state.cost_usage),
        run_finance_agent(state.intake_data, ledger=state.cost_usage),
        run_marketing_agent(state.intake_data, ledger=state.cost_usage),
    )

    return {
        "market_analysis": market,
        "finance_projection": finance,
        "marketing_strategy": marketing,
    }


async def _node_risk(state: PlanState) -> dict[str, Any]:
    if state.intake_data is None:
        raise RuntimeError("intake_data missing at risk stage")
    risk = await run_risk_agent(
        state.intake_data,
        market=state.market_analysis,
        ledger=state.cost_usage,
    )
    return {"risk_assessment": risk}


async def _node_compile(state: PlanState) -> dict[str, Any]:
    if not all(
        [
            state.intake_data,
            state.market_analysis,
            state.finance_projection,
            state.marketing_strategy,
            state.risk_assessment,
        ]
    ):
        raise RuntimeError("Missing upstream outputs at compile stage")

    state.status = "compiling"
    plan = await run_compiler_agent(
        intake=state.intake_data,  # type: ignore[arg-type]
        market=state.market_analysis,  # type: ignore[arg-type]
        marketing=state.marketing_strategy,  # type: ignore[arg-type]
        finance=state.finance_projection,  # type: ignore[arg-type]
        risk=state.risk_assessment,  # type: ignore[arg-type]
        ledger=state.cost_usage,
    )
    return {"compiled_plan": plan, "status": "done"}


def build_graph() -> Any:
    """Compile the LangGraph workflow for the research + compile pipeline."""
    graph: StateGraph = StateGraph(PlanState)
    graph.add_node("research", _node_parallel_research)
    graph.add_node("risk", _node_risk)
    graph.add_node("compile", _node_compile)

    graph.set_entry_point("research")
    graph.add_edge("research", "risk")
    graph.add_edge("risk", "compile")
    graph.add_edge("compile", END)

    return graph.compile()


async def run_research_pipeline(state: PlanState) -> PlanState:
    """Execute the full research + compile pipeline on a state that has ``intake_data.ready``."""
    if state.intake_data is None or not state.intake_data.ready:
        raise RuntimeError("intake_data must be ready before running research pipeline")

    app = build_graph()
    result = await app.ainvoke(state)

    # LangGraph returns a dict-like result — coerce back to PlanState for type safety.
    if isinstance(result, PlanState):
        return result
    return PlanState.model_validate(result)
