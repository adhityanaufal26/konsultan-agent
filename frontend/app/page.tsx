import Link from 'next/link';
import { ArrowRight, BarChart3, Coins, Megaphone, ShieldAlert, Sparkles } from 'lucide-react';

export default function LandingPage() {
  return (
    <main className="min-h-screen">
      {/* Hero */}
      <section className="container mx-auto px-4 py-20 md:py-32">
        <div className="mx-auto max-w-3xl text-center">
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-border bg-secondary px-4 py-1.5 text-sm text-muted-foreground">
            <Sparkles className="h-4 w-4 text-primary" />
            <span>Powered by multi-agent AI (Claude Opus + Sonnet + Haiku)</span>
          </div>
          <h1 className="text-4xl font-bold tracking-tight md:text-6xl">
            Dari ide jadi <span className="text-primary">business plan</span> lengkap dalam 5 menit
          </h1>
          <p className="mt-6 text-lg text-muted-foreground md:text-xl">
            PlanMate AI adalah konsultan bisnis virtual untuk UMKM Indonesia. Tanya-jawab interaktif,
            analisis pasar real, proyeksi keuangan, strategi marketing, dan analisis risiko — semua
            dalam satu PDF siap pakai.
          </p>
          <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Link
              href="/chat"
              className="inline-flex h-12 items-center justify-center gap-2 rounded-lg bg-primary px-8 text-base font-semibold text-primary-foreground shadow-sm transition hover:opacity-90"
            >
              Mulai Business Plan Gratis
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              href="https://github.com/adhityanaufal26/bot-manage-money"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex h-12 items-center justify-center rounded-lg border border-border bg-background px-8 text-base font-semibold transition hover:bg-secondary"
            >
              ⭐ Lihat di GitHub
            </Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="container mx-auto px-4 py-20">
        <div className="mx-auto mb-12 max-w-2xl text-center">
          <h2 className="text-3xl font-bold md:text-4xl">4 Konsultan Spesialis dalam Satu Agent</h2>
          <p className="mt-4 text-muted-foreground">
            Setiap bagian business plan ditangani oleh AI agent yang berbeda — bukan satu
            prompt generic.
          </p>
        </div>
        <div className="mx-auto grid max-w-5xl gap-6 md:grid-cols-2 lg:grid-cols-4">
          <FeatureCard
            icon={<BarChart3 className="h-6 w-6" />}
            title="Market Research"
            desc="Analisis pasar berbasis data nyata (web search + BPS + OJK). Bukan template generic."
          />
          <FeatureCard
            icon={<Coins className="h-6 w-6" />}
            title="Finance Projection"
            desc="Proyeksi 12 bulan, BEP, ROI. Kalkulasi pakai Python deterministic, bukan ngarang angka."
          />
          <FeatureCard
            icon={<Megaphone className="h-6 w-6" />}
            title="Marketing Strategy"
            desc="Channel yang relevan (TikTok, Shopee, WA Business). Timeline 90-hari, budget breakdown."
          />
          <FeatureCard
            icon={<ShieldAlert className="h-6 w-6" />}
            title="Risk Analysis"
            desc="Regulasi (NIB, PIRT, BPOM), kompetitor, risiko operasional. Lengkap dengan mitigation plan."
          />
        </div>
      </section>

      {/* How it works */}
      <section className="bg-secondary/30 py-20">
        <div className="container mx-auto px-4">
          <div className="mx-auto max-w-2xl text-center">
            <h2 className="text-3xl font-bold md:text-4xl">Cara Kerjanya</h2>
          </div>
          <div className="mx-auto mt-12 grid max-w-4xl gap-8 md:grid-cols-3">
            <StepCard
              step={1}
              title="Cerita ide bisnismu"
              desc="Intake agent tanya-jawab interaktif sampai paham konteks (modal, target market, USP)."
            />
            <StepCard
              step={2}
              title="AI riset & hitung"
              desc="4 agent spesialis jalan paralel: market, finance, marketing, risk. Real-time streaming."
            />
            <StepCard
              step={3}
              title="Download PDF"
              desc="Business plan 15-20 halaman, terstruktur, siap dibawa ke bank atau investor."
            />
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="container mx-auto px-4 py-20">
        <div className="mx-auto max-w-3xl rounded-2xl border border-border bg-card p-10 text-center shadow-sm">
          <h2 className="text-3xl font-bold md:text-4xl">Siap validasi ide bisnismu?</h2>
          <p className="mt-4 text-muted-foreground">
            Gratis untuk plan pertama. Tidak perlu kartu kredit.
          </p>
          <Link
            href="/chat"
            className="mt-8 inline-flex h-12 items-center justify-center gap-2 rounded-lg bg-primary px-8 text-base font-semibold text-primary-foreground shadow-sm transition hover:opacity-90"
          >
            Mulai Sekarang
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="container mx-auto flex flex-col items-center justify-between gap-4 px-4 text-sm text-muted-foreground md:flex-row">
          <p>© 2025 PlanMate AI — MIT License</p>
          <div className="flex gap-6">
            <Link href="/docs" className="hover:text-foreground">
              Docs
            </Link>
            <Link
              href="https://github.com/adhityanaufal26/bot-manage-money"
              className="hover:text-foreground"
            >
              GitHub
            </Link>
          </div>
        </div>
      </footer>
    </main>
  );
}

function FeatureCard({
  icon,
  title,
  desc,
}: {
  icon: React.ReactNode;
  title: string;
  desc: string;
}) {
  return (
    <div className="rounded-xl border border-border bg-card p-6 transition hover:shadow-md">
      <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-lg bg-primary/10 text-primary">
        {icon}
      </div>
      <h3 className="text-lg font-semibold">{title}</h3>
      <p className="mt-2 text-sm text-muted-foreground">{desc}</p>
    </div>
  );
}

function StepCard({ step, title, desc }: { step: number; title: string; desc: string }) {
  return (
    <div className="text-center">
      <div className="mx-auto mb-4 inline-flex h-12 w-12 items-center justify-center rounded-full bg-primary text-lg font-bold text-primary-foreground">
        {step}
      </div>
      <h3 className="text-lg font-semibold">{title}</h3>
      <p className="mt-2 text-sm text-muted-foreground">{desc}</p>
    </div>
  );
}
