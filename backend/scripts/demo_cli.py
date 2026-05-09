"""Interactive CLI demo for PlanMate AI.

Usage:
    cd backend
    pip install -e ".[dev]"
    export ANTHROPIC_API_KEY=sk-ant-xxx
    python scripts/demo_cli.py

The script:
1. asks for your business idea,
2. runs the intake agent until ready (or max-turns),
3. runs the full research pipeline,
4. writes the resulting plan to ``plan.html`` and prints the summary.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

# Make backend/ importable when running from repo root or backend/.
_HERE = Path(__file__).resolve().parent
_BACKEND = _HERE.parent
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from app.agents.intake_agent import next_question  # noqa: E402
from app.graph.workflow import run_research_pipeline, step_intake_turn  # noqa: E402
from app.schemas.state import Message, PlanState  # noqa: E402
from app.services.pdf_renderer import render_html  # noqa: E402


def _banner() -> None:
    print("=" * 70)
    print("  PlanMate AI — CLI Demo")
    print("  Multi-agent business plan generator (Claude Opus + Sonnet + Haiku)")
    print("=" * 70)


async def _run() -> None:
    _banner()

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("\n⚠️  ANTHROPIC_API_KEY belum di-set. Export dulu:")
        print("    export ANTHROPIC_API_KEY=sk-ant-xxx\n")
        sys.exit(1)

    idea = input("\n📝 Ceritakan ide bisnismu (1 paragraf):\n> ").strip()
    if len(idea) < 10:
        print("❌ Ide terlalu singkat (minimal 10 karakter).")
        sys.exit(1)

    state = PlanState(
        session_id="cli-demo",
        business_idea=idea,
        conversation=[Message(role="user", content=idea)],
    )

    # First question
    print("\n⏳ Agent menyiapkan pertanyaan pertama…")
    q = await next_question(
        business_idea=state.business_idea,
        conversation=state.conversation,
        ledger=state.cost_usage,
    )
    state.conversation.append(Message(role="assistant", content=q))
    print(f"\n🤖 {q}")

    # Intake loop
    while state.status == "intake":
        answer = input("\n> ").strip()
        if not answer:
            continue
        if answer.lower() in {"quit", "exit", ":q"}:
            print("👋 Sampai jumpa!")
            return

        state = await step_intake_turn(state, answer)
        last_msg = state.conversation[-1].content
        print(f"\n🤖 {last_msg}")
        print(f"   [cost so far: ${state.cost_usage.total_cost_usd:.4f}]")

    # Research pipeline
    print("\n" + "=" * 70)
    print("🚀 Intake selesai. Menjalankan pipeline multi-agent…")
    print("   (Market + Finance + Marketing paralel → Risk → Compile)")
    print("=" * 70)

    state = await run_research_pipeline(state)

    if state.compiled_plan is None:
        print("\n❌ Gagal menghasilkan plan. Cek log di atas.")
        sys.exit(1)

    plan = state.compiled_plan

    # Write HTML to disk
    out_path = Path("plan.html")
    out_path.write_text(render_html(plan), encoding="utf-8")

    print("\n" + "=" * 70)
    print("✅ Business Plan selesai!")
    print("=" * 70)
    print(f"💾 Tersimpan di: {out_path.absolute()}")
    print(f"💰 Total cost: ${plan.metadata.total_cost_usd:.4f}")
    print(
        "🔢 Tokens: "
        f"{plan.metadata.total_input_tokens} input / "
        f"{plan.metadata.total_output_tokens} output"
    )
    print("\n📋 Ringkasan Eksekutif:\n")
    print(plan.executive_summary[:600] + ("…" if len(plan.executive_summary) > 600 else ""))
    print("\n💡 Buka file plan.html di browser untuk melihat full plan.")


if __name__ == "__main__":
    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted. Bye!")
