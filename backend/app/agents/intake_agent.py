"""Intake agent — interactive Q&A to collect business idea context.

Two operating modes:

- ``next_question`` — read the conversation so far, return the next question
  (or a short confirmation if enough info has been gathered).
- ``extract`` — once the dialogue is long enough, extract structured
  :class:`IntakeData` from it.

The graph (see ``app.graph.workflow``) alternates between these until
``intake_data.ready == True`` or the turn cap is hit.
"""

from __future__ import annotations

from app.agents._llm import chat_structured, chat_text
from app.logging_setup import get_logger
from app.prompts import INTAKE_SYSTEM
from app.schemas.intake import IntakeData
from app.schemas.state import CostLedger, Message

log = get_logger(__name__)

MAX_TURNS = 8


def _format_conversation(conversation: list[Message]) -> str:
    """Render the conversation as a chat transcript for the LLM."""
    if not conversation:
        return "(Belum ada percakapan.)"
    lines = []
    for msg in conversation:
        who = "User" if msg.role == "user" else "Agent"
        lines.append(f"{who}: {msg.content}")
    return "\n".join(lines)


async def next_question(
    *,
    business_idea: str,
    conversation: list[Message],
    ledger: CostLedger | None = None,
) -> str:
    """Generate the next intake question (or a closing confirmation)."""
    transcript = _format_conversation(conversation)
    user_prompt = (
        f"Ide bisnis awal:\n{business_idea}\n\n"
        f"Percakapan sejauh ini:\n{transcript}\n\n"
        "Tugas: balas dengan SATU pertanyaan lanjutan yang paling penting "
        "untuk melengkapi konteks. Kalau info sudah cukup untuk business plan, "
        "balas: 'Oke, info sudah cukup. Saya mulai analisis sekarang.'"
    )
    return await chat_text(
        role="fast",
        system=INTAKE_SYSTEM,
        user=user_prompt,
        max_tokens=400,
        temperature=0.5,
        ledger=ledger,
    )


async def extract_intake_data(
    *,
    business_idea: str,
    conversation: list[Message],
    ledger: CostLedger | None = None,
) -> IntakeData:
    """Extract structured :class:`IntakeData` from the conversation so far."""
    transcript = _format_conversation(conversation)
    user_prompt = (
        f"Ide bisnis:\n{business_idea}\n\n"
        f"Percakapan:\n{transcript}\n\n"
        "Ekstrak informasi terstruktur sesuai schema. "
        "Set ``ready=true`` hanya jika semua field wajib sudah jelas. "
        "Kalau ada yang tidak disebutkan, buat estimasi wajar dan catat di ``notes`` "
        "+ masukkan nama field ke ``missing_fields``."
    )
    data = await chat_structured(
        role="fast",
        system=INTAKE_SYSTEM,
        user=user_prompt,
        schema=IntakeData,
        max_tokens=2048,
        temperature=0.1,
        ledger=ledger,
    )
    log.info(
        "intake.extracted",
        ready=data.ready,
        missing=data.missing_fields,
        category=data.business_category,
    )
    return data


def should_stop_intake(conversation: list[Message], intake_data: IntakeData | None) -> bool:
    """Graph-friendly predicate: stop the intake loop when ready or capped."""
    if intake_data is not None and intake_data.ready:
        return True
    # count only user messages — agent replies don't count as "turns"
    user_turns = sum(1 for m in conversation if m.role == "user")
    return user_turns >= MAX_TURNS
