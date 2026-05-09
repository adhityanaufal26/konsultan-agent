# PlanMate AI 🚀

> **Multi-agent AI konsultan bisnis untuk UMKM Indonesia.** Dari ide jadi business plan lengkap dalam ~5 menit.

[![Backend CI](https://github.com/adhityanaufal26/konsultan-agent/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/adhityanaufal26/konsultan-agent/actions/workflows/backend-ci.yml)
[![Frontend CI](https://github.com/adhityanaufal26/konsultan-agent/actions/workflows/frontend-ci.yml/badge.svg)](https://github.com/adhityanaufal26/konsultan-agent/actions/workflows/frontend-ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)
[![LangGraph](https://img.shields.io/badge/Built%20with-LangGraph-1C3C3C.svg)](https://langchain-ai.github.io/langgraph/)
[![Claude](https://img.shields.io/badge/LLM-Claude%20(Opus%20%7C%20Sonnet%20%7C%20Haiku)-D97757.svg)](https://www.anthropic.com/)

---

## ✨ Kenapa PlanMate AI?

Jutaan calon entrepreneur di Indonesia punya ide bisnis tapi bingung mulai dari mana. Konsultan bisnis profesional mahal (Rp 5-20 juta per plan), template gratis di internet generik banget. **PlanMate AI** jadi jalan tengah: konsultan "4-in-1" yang:

- 🗣️ **Tanya-jawab interaktif** dalam Bahasa Indonesia (intake agent paham konteks UMKM lokal)
- 📊 **Analisis pasar real** pakai web search + data BPS/OJK
- 💰 **Proyeksi finansial** dengan kalkulasi nyata (bukan cuma template)
- 📣 **Strategi marketing** sesuai channel yang relevan (TikTok, Shopee, WA Business)
- ⚠️ **Analisis risiko** dari regulasi sampai kompetitor
- 📄 **Export PDF** business plan siap pakai

> **Ini bukan ChatGPT wrapper.** Ini multi-agent system dengan 6 agent spesialis yang berkolaborasi pakai LangGraph, punya tool use (web search, financial calculator, RAG), dan stateful workflow yang bisa di-resume.

## 🧠 Arsitektur Multi-Agent

```
                    ┌─────────────────┐
                    │   Orchestrator  │  Claude Opus 4
                    │   (Coordinator) │
                    └────────┬────────┘
                             │
      ┌──────────┬───────────┼───────────┬──────────┐
      ▼          ▼           ▼           ▼          ▼
 ┌────────┐ ┌────────┐ ┌──────────┐ ┌─────────┐ ┌────────┐
 │Intake  │ │Market  │ │Finance   │ │Marketing│ │ Risk   │
 │(Haiku) │ │(Opus)  │ │(Sonnet)  │ │(Sonnet) │ │(Opus)  │
 └────────┘ └────┬───┘ └─────┬────┘ └─────────┘ └────────┘
                 │           │
                 ▼           ▼
           ┌─────────┐  ┌────────────┐
           │Tavily   │  │Calculator  │
           │Search   │  │+ RAG UMKM  │
           └─────────┘  └────────────┘
                 │
                 ▼
            ┌──────────┐
            │ Compiler │  → PDF Business Plan
            └──────────┘
```

**Pola: Orchestrator + Specialists dengan cost-aware model routing.** Detail di [`docs/ARCHITECTURE.md`](./docs/ARCHITECTURE.md) dan [`docs/AGENT_DESIGN.md`](./docs/AGENT_DESIGN.md).

## 🏗️ Tech Stack

| Layer | Tech |
|---|---|
| Agent framework | [LangGraph](https://langchain-ai.github.io/langgraph/) (state machine, checkpointing) |
| LLM | [Anthropic Claude](https://www.anthropic.com/) (Opus 4 / Sonnet 4 / Haiku — cost-aware routing) |
| Backend | [FastAPI](https://fastapi.tiangolo.com/) + WebSocket (streaming) |
| Frontend | [Next.js 14](https://nextjs.org/) + TypeScript + TailwindCSS + shadcn/ui |
| Database | [Supabase](https://supabase.com/) (Postgres + pgvector + Auth) |
| Web search | [Tavily AI](https://tavily.com/) |
| PDF | WeasyPrint |
| Observability | [LangSmith](https://smith.langchain.com/) |
| Deploy | Railway (backend) + Vercel (frontend) |

## 🚀 Quickstart (Local Dev)

### Prasyarat
- Docker & Docker Compose
- Node.js 20+
- Python 3.11+
- API keys: [Anthropic](https://console.anthropic.com/), [Tavily](https://tavily.com/) (opsional untuk web search)

### 1. Clone & setup env
```bash
git clone https://github.com/adhityanaufal26/konsultan-agent.git
cd konsultan-agent
cp .env.example .env
# Isi ANTHROPIC_API_KEY dan TAVILY_API_KEY di .env
```

### 2. Jalankan dengan Docker Compose
```bash
docker compose up --build
```

Backend → http://localhost:8000  
Frontend → http://localhost:3000  
API docs → http://localhost:8000/docs

### 3. Atau jalankan manual (dev mode)

**Backend:**
```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 📖 Contoh Penggunaan (API)

```bash
# Mulai session baru
curl -X POST http://localhost:8000/api/sessions \
  -H "Content-Type: application/json" \
  -d '{"business_idea": "Coffee shop specialty di Jogja untuk mahasiswa"}'

# Response: {"session_id": "abc-123", ...}

# Lanjut percakapan
curl -X POST http://localhost:8000/api/sessions/abc-123/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Modal awal saya sekitar 50 juta"}'

# Generate business plan (setelah intake cukup)
curl -X POST http://localhost:8000/api/sessions/abc-123/generate

# Download PDF
curl http://localhost:8000/api/plans/abc-123/pdf -o business-plan.pdf
```

Web UI: kunjungi http://localhost:3000 dan ikuti intake chat.

## 🧪 Testing

```bash
# Backend
cd backend
pytest -v

# Frontend
cd frontend
npm run test
npm run lint
```

## 📁 Struktur Repo

```
planmate-ai/
├── backend/              FastAPI + LangGraph multi-agent
│   ├── app/
│   │   ├── agents/       6 specialist agents
│   │   ├── tools/        Web search, calculator, RAG
│   │   ├── graph/        LangGraph workflow DAG
│   │   ├── api/          REST + WebSocket routes
│   │   ├── prompts/      Prompt templates (ID)
│   │   └── services/     PDF generation, etc.
│   ├── data/             Seed UMKM knowledge (BPS, regulasi)
│   └── tests/
├── frontend/             Next.js 14 app router
│   ├── app/              Landing, chat, plan viewer, dashboard
│   └── components/
├── docs/                 Architecture, agent design, demo
└── .github/workflows/    CI/CD
```

## 💰 Cost Breakdown

Karena pakai **cost-aware model routing**, biaya per business plan lengkap diperkirakan:

| Fase | Model | Token (approx) | Cost |
|---|---|---|---|
| Intake Q&A (3-5 turn) | Haiku | ~5k | $0.005 |
| Market research | Opus 4 | ~8k | $0.40 |
| Finance projection | Sonnet 4 | ~6k | $0.07 |
| Marketing strategy | Sonnet 4 | ~5k | $0.06 |
| Risk analysis | Opus 4 | ~6k | $0.30 |
| Compile & format | Haiku | ~10k | $0.01 |
| **Total** | | | **~$0.85/plan** |

User juga bisa **bring-your-own-API-key** lewat settings page.

## 🗺️ Roadmap

- [x] Phase 1: Scaffolding & foundation
- [ ] Phase 2: Agent core (LangGraph workflow + 6 agents)
- [ ] Phase 3: API layer + Supabase persistence
- [ ] Phase 4: Next.js frontend
- [ ] Phase 5: RAG seeding + deploy + demo

Lihat detail di [`docs/DEMO.md`](./docs/DEMO.md).

## 🤝 Kontribusi

Welcome! Baca [`CONTRIBUTING.md`](./CONTRIBUTING.md) dulu.

## 📄 License

MIT © 2025 Adhitya Naufal — lihat [`LICENSE`](./LICENSE).

## 🙏 Kredit

- [Anthropic Claude](https://www.anthropic.com/) untuk reasoning
- [LangChain & LangGraph](https://www.langchain.com/) untuk agent framework
- [Tavily](https://tavily.com/) untuk web search
- Data referensi: [BPS](https://www.bps.go.id/), [OJK](https://www.ojk.go.id/), [KemenkopUKM](https://kemenkopukm.go.id/)
