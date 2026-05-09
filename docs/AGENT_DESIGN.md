# Agent Design — PlanMate AI

Dokumen ini menjelaskan *peran*, *prompt strategy*, dan *output contract* tiap agent. Prompt lengkapnya di [`backend/app/prompts/`](../backend/app/prompts/).

---

## 1. Intake Agent (Haiku)

**Tujuan:** Tanya-jawab interaktif sampai punya cukup info buat generate plan.

**Wajib dapat:**
- Nama/kategori bisnis (F&B, jasa, retail, digital, dll)
- Target market (segmen, lokasi, demografi)
- Modal awal (rentang Rp)
- Model bisnis (B2C/B2B, offline/online/hybrid)
- Kompetitor yang dikenal
- Unique selling point (USP) yang dibayangkan

**Strategi prompt:**
- Tanya **satu pertanyaan per turn** (jangan overwhelm)
- Reframe pertanyaan kalau user jawab terlalu singkat
- Deteksi jawaban "saya gak tau" → kasih opsi atau contoh
- Output structured (Pydantic) saat `ready=true`:

```python
class IntakeData(BaseModel):
    business_category: str
    target_market: TargetMarket
    initial_capital_idr: int
    capital_range: Literal["<10jt", "10-50jt", "50-200jt", "200jt-1M", ">1M"]
    business_model: Literal["B2C", "B2B", "B2B2C", "C2C"]
    channels: list[Literal["offline", "online-marketplace", "social-media", "own-website", "distributor"]]
    known_competitors: list[str]
    usp_hypothesis: str
    location: Location | None
    ready: bool
    missing_fields: list[str]
```

**Guard:** Max 8 turn. Kalau masih belum ready, Intake Agent akan "give best effort" dengan assumption yang dijelaskan ke user.

---

## 2. Market Research Agent (Opus 4)

**Tujuan:** Riset pasar berbasis data nyata, bukan generic fluff.

**Tools:**
- `tavily_search` — cari kompetitor, tren industri, news relevan
- `rag_search` — data BPS (pertumbuhan sektor), OJK, laporan KemenkopUKM

**Output:**
```python
class MarketReport(BaseModel):
    industry_overview: str                # 2-3 paragraf
    market_size_estimate: MarketSize      # TAM/SAM/SOM dalam IDR
    growth_rate_pct: float
    target_segments: list[Segment]        # demografi + psikografi
    competitors: list[Competitor]         # top 3-5, dengan USP mereka
    market_gaps: list[str]                # peluang yang belum dieksplorasi
    trends: list[Trend]                   # relevan untuk 1-2 tahun ke depan
    sources: list[Source]                 # URL / referensi (auditable)
```

**Strategi prompt:**
- Chain-of-thought explicit: "Sebelum answer, jelaskan reasoning pakai data dari tools"
- Wajib cite source (URL dari Tavily atau chunk ID dari RAG)
- Kalau data tidak ada, bilang "estimasi berdasarkan analogi X" — bukan ngarang

---

## 3. Finance Agent (Sonnet 4)

**Tujuan:** Proyeksi keuangan realistis dengan kalkulasi deterministic.

**Tools:**
- `financial_calculator` — Python function yang compute BEP, cash flow bulanan, IRR, payback period. Ini **sumber truth numerik**, bukan LLM.

**Output:**
```python
class FinanceReport(BaseModel):
    assumptions: list[Assumption]         # yang dipakai dalam proyeksi
    initial_investment: Breakdown         # modal: sewa, alat, stok awal, dll
    monthly_opex: Breakdown               # fixed + variable
    revenue_model: RevenueModel           # pricing, volume, channel split
    projection_12m: list[MonthlyPnL]      # 12 bulan
    break_even_month: int
    payback_period_months: int
    roi_year1_pct: float
    funding_recommendation: Funding       # bootstrap / loan (KUR) / investor
```

**Strategi prompt:**
- Agent propose angka → call `financial_calculator` untuk validate → kalau aneh, revise
- Explicit "konservatif vs optimis vs realistis" — 3 skenario

---

## 4. Marketing Agent (Sonnet 4)

**Tujuan:** Strategi marketing yang actionable, channel-specific.

**Tools:** (optional) `tavily_search` untuk bench rata-rata CPC/CPM Indonesia.

**Output:**
```python
class MarketingReport(BaseModel):
    positioning_statement: str
    brand_voice: BrandVoice
    target_persona: list[Persona]
    channels: list[ChannelStrategy]       # Instagram, TikTok, Shopee, GMB, dll
    content_pillars: list[str]
    launch_playbook: list[LaunchStep]     # timeline 90-hari
    budget_allocation_pct: dict[str, int] # channel -> % dari budget
    kpi_targets: list[KPI]
```

**Strategi prompt:**
- Channel recommendation **berdasar target market** dari intake (bukan template)
- Contoh konten konkret, bukan generic ("posting edukasi")

---

## 5. Risk Agent (Opus 4)

**Tujuan:** Identifikasi risiko multidimensi: regulasi, operasional, finansial, market.

**Tools:**
- `tavily_search` — regulasi terbaru, kasus bisnis sejenis yang gagal
- `rag_search` — dokumen OJK, Kemenkop, izin usaha (NIB, PIRT, BPOM, dll)

**Output:**
```python
class RiskReport(BaseModel):
    risks: list[Risk]                     # tiap risk punya likelihood, impact, mitigation
    regulatory_requirements: list[Regulation]  # NIB, NPWP, izin sektor, dll
    compliance_timeline: list[Deadline]
    red_flags: list[str]                  # hal yang harus diwaspadai user
    exit_scenarios: list[str]             # kalau gagal, strategi stop-loss
```

**Strategi prompt:**
- Wajib reference regulasi **by name** (contoh: "PP No. 5/2021 tentang Perizinan Berbasis Risiko")
- Likelihood × Impact matrix

---

## 6. Compiler Agent (Haiku)

**Tujuan:** Merge output semua agent jadi satu business plan terstruktur (markdown + JSON) yang siap di-render ke PDF.

**Input:** Semua report dari agent di atas.

**Output:**
```python
class BusinessPlan(BaseModel):
    executive_summary: str
    company_description: str
    market_analysis: MarketReport
    marketing_strategy: MarketingReport
    operations_plan: OperationsPlan
    financial_plan: FinanceReport
    risk_mitigation: RiskReport
    appendix: Appendix
    metadata: PlanMetadata                # generated_at, cost, tokens
```

**Strategi:**
- Tidak boleh menghasilkan konten baru (hanya reformat/rangkum)
- Consistency check: executive summary harus align dengan detail section

---

## Orchestrator Logic (LangGraph)

```python
# pseudo-code
async def orchestrate(state: PlanState):
    if not state.intake_data.ready:
        return "intake"
    
    # parallel branch
    tasks = [
        run_market_agent(state),
        run_finance_agent(state),
        run_marketing_agent(state),
    ]
    market, finance, marketing = await asyncio.gather(*tasks)
    
    # risk depends on market
    risk = await run_risk_agent(state, market_context=market)
    
    return await run_compiler(state, market, finance, marketing, risk)
```

## Error Handling

- Tiap agent di-wrap dengan retry (3x, exponential backoff) via `tenacity`
- Kalau 1 agent fail final, fallback ke template section + flag di UI
- Partial results tetap di-persist (user bisa re-run agent tertentu saja)

## Evaluation

Eval harness di [`backend/tests/eval/`](../backend/tests/eval/) untuk test:
- Intake completeness rate (apakah semua field ter-extract?)
- Finance number sanity (BEP masuk akal?)
- Plan coherence (cross-section consistency via LLM-as-judge)
