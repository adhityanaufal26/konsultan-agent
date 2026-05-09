"""Render a compiled :class:`BusinessPlan` to PDF (or HTML fallback)."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO

from jinja2 import Environment, select_autoescape

from app.logging_setup import get_logger
from app.schemas.plan import BusinessPlan

log = get_logger(__name__)


_TEMPLATE = """\
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>Business Plan — {{ plan.company_description[:60] }}</title>
  <style>
    @page { size: A4; margin: 2cm 2cm 2.5cm 2cm; }
    body { font-family: 'DejaVu Sans', 'Liberation Sans', sans-serif; color: #1a1a1a; line-height: 1.5; font-size: 10.5pt; }
    h1 { font-size: 22pt; color: #1e40af; margin: 0 0 0.3em; }
    h2 { font-size: 15pt; color: #1e40af; border-bottom: 2px solid #dbeafe; padding-bottom: 4px; margin-top: 1.6em; }
    h3 { font-size: 12pt; color: #1e3a8a; margin-top: 1.2em; }
    .meta { color: #64748b; font-size: 9pt; margin-bottom: 2em; }
    table { width: 100%; border-collapse: collapse; margin: 0.8em 0; font-size: 9.5pt; }
    th, td { border: 1px solid #e2e8f0; padding: 6px 8px; text-align: left; vertical-align: top; }
    th { background: #f1f5f9; font-weight: 600; }
    ul { padding-left: 1.2em; }
    li { margin: 0.2em 0; }
    .tag { display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 9pt; margin-right: 4px; }
    .tag-low { background: #dcfce7; color: #166534; }
    .tag-medium { background: #fef3c7; color: #92400e; }
    .tag-high { background: #fee2e2; color: #991b1b; }
    .tag-critical { background: #1e1b4b; color: white; }
    .footer { margin-top: 2em; padding-top: 0.8em; border-top: 1px solid #e2e8f0; color: #64748b; font-size: 8.5pt; }
  </style>
</head>
<body>
  <h1>Business Plan</h1>
  <div class="meta">
    Kategori: {{ plan.intake.business_category }} ·
    Lokasi: {{ plan.intake.location.city if plan.intake.location else "—" }} ·
    Generated: {{ generated_at }}
  </div>

  <h2>1. Ringkasan Eksekutif</h2>
  <p>{{ plan.executive_summary | replace("\n", "<br>") | safe }}</p>

  <h2>2. Deskripsi Bisnis</h2>
  <p>{{ plan.company_description }}</p>
  <ul>
    <li><strong>Produk/Jasa:</strong> {{ plan.intake.product_or_service }}</li>
    <li><strong>Target Market:</strong> {{ plan.intake.target_market.segment }}</li>
    <li><strong>Model Bisnis:</strong> {{ plan.intake.business_model }}</li>
    <li><strong>Modal Awal:</strong> Rp {{ "{:,.0f}".format(plan.intake.initial_capital_idr) }}</li>
    <li><strong>USP:</strong> {{ plan.intake.usp_hypothesis }}</li>
  </ul>

  <h2>3. Analisis Pasar</h2>
  <p>{{ plan.market_analysis.industry_overview }}</p>
  <h3>Ukuran Pasar (Estimasi)</h3>
  <ul>
    <li>TAM: Rp {{ "{:,.0f}".format(plan.market_analysis.market_size_estimate.tam_idr) }}</li>
    <li>SAM: Rp {{ "{:,.0f}".format(plan.market_analysis.market_size_estimate.sam_idr) }}</li>
    <li>SOM: Rp {{ "{:,.0f}".format(plan.market_analysis.market_size_estimate.som_idr) }}</li>
    <li>Growth rate: {{ plan.market_analysis.growth_rate_pct }}%</li>
  </ul>
  <p><em>{{ plan.market_analysis.market_size_estimate.reasoning }}</em></p>

  <h3>Kompetitor</h3>
  <table>
    <tr><th>Nama</th><th>Positioning</th><th>Kelebihan</th><th>Kelemahan</th></tr>
    {% for c in plan.market_analysis.competitors %}
    <tr>
      <td>{{ c.name }}</td>
      <td>{{ c.positioning }}</td>
      <td>{{ c.strengths | join(", ") }}</td>
      <td>{{ c.weaknesses | join(", ") }}</td>
    </tr>
    {% endfor %}
  </table>

  <h3>Peluang yang Bisa Diambil</h3>
  <ul>{% for g in plan.market_analysis.market_gaps %}<li>{{ g }}</li>{% endfor %}</ul>

  <h2>4. Strategi Marketing</h2>
  <p><strong>Positioning:</strong> {{ plan.marketing_strategy.positioning_statement }}</p>
  <p><strong>Brand voice:</strong> {{ plan.marketing_strategy.brand_voice }}</p>

  <h3>Channel Strategy</h3>
  <table>
    <tr><th>Channel</th><th>Alasan</th><th>Budget %</th><th>KPI</th></tr>
    {% for ch in plan.marketing_strategy.channels %}
    <tr>
      <td>{{ ch.channel }}</td>
      <td>{{ ch.why }}</td>
      <td>{{ ch.budget_pct }}%</td>
      <td>{{ ch.kpis | join(", ") }}</td>
    </tr>
    {% endfor %}
  </table>

  <h3>Launch Playbook (90 Hari)</h3>
  {% for step in plan.marketing_strategy.launch_playbook %}
  <p><strong>{{ step.phase }} ({{ step.day_range }}):</strong> {{ step.objective }}</p>
  <ul>{% for t in step.tasks %}<li>{{ t }}</li>{% endfor %}</ul>
  {% endfor %}

  <h2>5. Rencana Operasional</h2>
  <p><strong>Struktur Tim:</strong> {{ plan.operations_plan.team_structure }}</p>
  <h3>Proses Kunci</h3>
  <ul>{% for p in plan.operations_plan.key_processes %}<li>{{ p }}</li>{% endfor %}</ul>
  {% if plan.operations_plan.suppliers_or_vendors %}
  <h3>Supplier / Vendor</h3>
  <ul>{% for s in plan.operations_plan.suppliers_or_vendors %}<li>{{ s }}</li>{% endfor %}</ul>
  {% endif %}

  <h2>6. Proyeksi Keuangan</h2>
  <h3>Asumsi</h3>
  <ul>{% for a in plan.financial_plan.assumptions %}<li>{{ a }}</li>{% endfor %}</ul>

  <h3>Modal Awal — Total Rp {{ "{:,.0f}".format(plan.financial_plan.initial_investment.total_idr) }}</h3>
  <table>
    <tr><th>Item</th><th>IDR</th></tr>
    {% for k, v in plan.financial_plan.initial_investment.items.items() %}
    <tr><td>{{ k }}</td><td>Rp {{ "{:,.0f}".format(v) }}</td></tr>
    {% endfor %}
  </table>

  <h3>Opex Bulanan — Total Rp {{ "{:,.0f}".format(plan.financial_plan.monthly_opex.total_idr) }}</h3>
  <table>
    <tr><th>Item</th><th>IDR</th></tr>
    {% for k, v in plan.financial_plan.monthly_opex.items.items() %}
    <tr><td>{{ k }}</td><td>Rp {{ "{:,.0f}".format(v) }}</td></tr>
    {% endfor %}
  </table>

  <h3>Proyeksi 12 Bulan</h3>
  <table>
    <tr><th>Bulan</th><th>Revenue</th><th>Gross Profit</th><th>Net Profit</th><th>Cumulative</th></tr>
    {% for p in plan.financial_plan.projection_12m %}
    <tr>
      <td>{{ p.month }}</td>
      <td>Rp {{ "{:,.0f}".format(p.revenue_idr) }}</td>
      <td>Rp {{ "{:,.0f}".format(p.gross_profit_idr) }}</td>
      <td>Rp {{ "{:,.0f}".format(p.net_profit_idr) }}</td>
      <td>Rp {{ "{:,.0f}".format(p.cumulative_net_profit_idr) }}</td>
    </tr>
    {% endfor %}
  </table>

  <ul>
    <li><strong>Break-even:</strong> {% if plan.financial_plan.break_even_month %}bulan ke-{{ plan.financial_plan.break_even_month }}{% else %}belum tercapai di tahun ke-1{% endif %}</li>
    <li><strong>Payback period:</strong> {% if plan.financial_plan.payback_period_months %}{{ plan.financial_plan.payback_period_months }} bulan{% else %}>12 bulan{% endif %}</li>
    <li><strong>ROI Year 1:</strong> {{ plan.financial_plan.roi_year1_pct }}%</li>
    <li><strong>Funding:</strong> {{ plan.financial_plan.funding_recommendation.recommendation.upper() }} — {{ plan.financial_plan.funding_recommendation.rationale }}</li>
  </ul>

  <h2>7. Analisis Risiko & Compliance</h2>
  <h3>Risiko Utama</h3>
  <table>
    <tr><th>Risiko</th><th>Kategori</th><th>Likelihood</th><th>Impact</th><th>Mitigasi</th></tr>
    {% for r in plan.risk_mitigation.risks %}
    <tr>
      <td>{{ r.title }}</td>
      <td>{{ r.category }}</td>
      <td><span class="tag tag-{{ r.likelihood }}">{{ r.likelihood }}</span></td>
      <td><span class="tag tag-{{ r.impact }}">{{ r.impact }}</span></td>
      <td>{{ r.mitigation }}</td>
    </tr>
    {% endfor %}
  </table>

  <h3>Perizinan Wajib</h3>
  <ul>
    {% for reg in plan.risk_mitigation.regulatory_requirements %}
    <li><strong>{{ reg.name }}</strong> ({{ reg.authority }}) — {{ reg.description }}</li>
    {% endfor %}
  </ul>

  {% if plan.risk_mitigation.red_flags %}
  <h3>Red Flags</h3>
  <ul>{% for rf in plan.risk_mitigation.red_flags %}<li>{{ rf }}</li>{% endfor %}</ul>
  {% endif %}

  <div class="footer">
    Generated by PlanMate AI · Cost: ${{ "%.3f"|format(plan.metadata.total_cost_usd) }} ·
    {{ plan.metadata.total_input_tokens + plan.metadata.total_output_tokens }} tokens ·
    {{ generated_at }}
  </div>
</body>
</html>
"""


def render_html(plan: BusinessPlan) -> str:
    """Render the plan to an HTML string (also used when PDF deps unavailable)."""
    env = Environment(autoescape=select_autoescape(["html"]))
    template = env.from_string(_TEMPLATE)
    return template.render(
        plan=plan,
        generated_at=plan.metadata.generated_at.strftime("%d %b %Y %H:%M UTC"),
    )


def render_pdf(plan: BusinessPlan) -> bytes:
    """Render the plan to a PDF byte stream.

    Falls back to HTML (as bytes) if WeasyPrint isn't installed — callers can
    check the content-type and react accordingly, but in the Docker image
    WeasyPrint is preinstalled so this is primarily a dev-ergonomics fallback.
    """
    html = render_html(plan)
    try:
        from weasyprint import HTML  # type: ignore[import-not-found]
    except ImportError:
        log.warning("pdf.fallback.html", reason="weasyprint not installed")
        return html.encode("utf-8")

    buffer = BytesIO()
    HTML(string=html).write_pdf(target=buffer)
    log.info("pdf.rendered", size_bytes=buffer.tell())
    return buffer.getvalue()


def plan_filename(plan: BusinessPlan) -> str:
    """Friendly filename for the PDF download."""
    stamp = datetime.utcnow().strftime("%Y%m%d-%H%M")
    cat = plan.intake.business_category.lower().replace(" ", "-")[:30]
    return f"planmate-{cat}-{stamp}.pdf"
