# Architecture — PlanMate AI

## Overview

PlanMate AI adalah multi-agent system yang menggenerasi business plan lengkap untuk UMKM Indonesia melalui tanya-jawab interaktif. Sistem di-orchestrate pakai **LangGraph** sebagai state machine, dengan **cost-aware model routing** ke 3 tier Claude (Opus / Sonnet / Haiku).

## High-Level Flow

```
User                           Backend (FastAPI + LangGraph)
 │                                       │
 │  POST /api/sessions {idea}            │
 ├──────────────────────────────────────▶│
 │                                       ├─▶ Intake Agent (Haiku)
 │  ◀── stream: "Modalnya berapa?" ──────┤     ↳ gather missing info
 │                                       │
 │  POST /chat {message}                 │
 ├──────────────────────────────────────▶├─▶ Intake Agent loop
 │                                       │     ↳ sampai `ready=true`
 │                                       │
 │  POST /generate                       │
 ├──────────────────────────────────────▶├─▶ Orchestrator (Opus)
 │                                       │     ├─▶ Market Agent  ┐
 │                                       │     ├─▶ Finance Agent ├─ parallel
 │                                       │     ├─▶ Marketing Agt ┘
 │                                       │     └─▶ Risk Agent (Opus, serial, depends on market)
 │                                       │
 │  WS: progress updates                 │
 │  ◀── stream sections as they finish ──┤
 │                                       │
 │                                       ├─▶ Compiler Agent (Haiku)
 │                                       │     ↳ merge jadi structured plan
 │                                       │
 │  GET /plans/{id}/pdf                  │
 ├──────────────────────────────────────▶├─▶ PDF service (WeasyPrint)
 │  ◀─── application/pdf ────────────────┤
```

## LangGraph State Machine

State yang di-share antar node:

```python
class PlanState(TypedDict):
    session_id: str
    business_idea: str
    conversation: list[Message]         # intake dialogue
    intake_data: IntakeData | None      # structured output dari intake
    market_analysis: MarketReport | None
    finance_projection: FinanceReport | None
    marketing_strategy: MarketingReport | None
    risk_assessment: RiskReport | None
    compiled_plan: BusinessPlan | None
    status: Literal["intake", "researching", "compiling", "done", "error"]
    errors: list[str]
    cost_usage: CostLedger              # track token per model
```

### Node Graph

```
         ┌──────────┐
         │ intake   │◀──┐
         └────┬─────┘   │ (loop sampai ready=true)
              │         │
      ready?  │─────────┘
              │ yes
              ▼
       ┌──────────────┐
       │ orchestrator │   ← decide what to run, in parallel
       └──────┬───────┘
              │
     ┌────────┼────────┐
     ▼        ▼        ▼
  market   finance  marketing        (parallel branch — asyncio.gather)
     │        │        │
     └────┬───┴────────┘
          ▼
       ┌──────┐
       │ risk │          (depends on market output)
       └──┬───┘
          ▼
     ┌──────────┐
     │ compiler │
     └────┬─────┘
          ▼
         END
```

Implementasi lihat [`backend/app/graph/workflow.py`](../backend/app/graph/workflow.py).

## Cost-Aware Model Routing

| Agent | Model | Alasan |
|---|---|---|
| Intake | Haiku | Pertanyaan pendek, turn-taking cepat, murah |
| Market | **Opus 4** | Reasoning berat, integrasi web search, insight kualitatif |
| Finance | Sonnet 4 | Kalkulasi numerik dibantu Python tool, tidak butuh Opus |
| Marketing | Sonnet 4 | Kreatif tapi tidak butuh reasoning maksimal |
| Risk | **Opus 4** | Reasoning multi-dimensi (regulasi, finansial, operasional) |
| Compiler | Haiku | Formatting saja, model fast cukup |

Router di [`backend/app/agents/_model_router.py`](../backend/app/agents/_model_router.py) pilih model berdasarkan `agent_role` dan fallback chain kalau rate-limited.

## Tool Use

Agent punya akses ke tool yang beneran (bukan hallucinated):

- **`tavily_search(query)`** — Web search AI-native, dipakai Market & Risk agent
- **`financial_calculator(revenue, cogs, opex, ...)`** — Python deterministic calc (BEP, cash flow, IRR), dipakai Finance agent
- **`rag_search(query, k=5)`** — Retrieve dari pgvector knowledge base (BPS, OJK, regulasi, NIB guide), dipakai Market & Risk

Tool call pattern (Anthropic tool use API): agent call → executor run tool → hasil feedback ke agent → final response.

## Persistence Layer

```sql
users              (id, email, created_at)
sessions           (id, user_id, business_idea, status, created_at)
messages           (id, session_id, role, content, created_at)
plans              (id, session_id, sections JSONB, cost_usd, created_at)
knowledge_chunks   (id, source, content, embedding VECTOR(1536))
api_keys           (id, user_id, provider, encrypted_key)  ← BYOK
```

Checkpointing LangGraph juga disimpan di Postgres (tabel `checkpoints` auto-managed oleh `PostgresSaver`).

## Scalability Notes

- **Streaming**: WebSocket push tiap agent selesai (bukan tunggu semua, UX terasa cepat)
- **Caching**: Market research di-cache 24h per business idea (hashed) — hemat biaya
- **Rate limit**: Per-user quota di Redis (kalau nanti scale)
- **Async I/O**: FastAPI async, Anthropic SDK pakai `AsyncAnthropic`
- **Horizontal scale**: Backend stateless, session state di Postgres — bisa add replica

## Security

- `.env` **tidak** di-commit (enforced via `.gitignore`)
- User BYOK key di-encrypt pakai Fernet sebelum disimpan DB
- CORS whitelist eksplisit
- Rate limit per IP (via `slowapi`)
- SQL injection protected via SQLAlchemy parameterized queries
- Pydantic validation di semua endpoint

## Observability

- **LangSmith** tracing otomatis kalau `LANGSMITH_TRACING=true` — lihat agent chain, token cost, latency
- Structured logs (JSON) via `structlog`
- Prometheus `/metrics` endpoint untuk deploy production
