# Demo Guide

> **Live demo:** _coming after Phase 5 deploy_  
> Video walkthrough: _TBD_

## Scenario 1: Coffee Shop Specialty (Jogja)

Input:
> "Saya mau buka coffee shop specialty di sekitar UGM Jogja. Target: mahasiswa + young professional. Modal Rp 80 juta."

Expected flow:
1. Intake agent tanya: positioning (grab-and-go vs dine-in?), hours, tim
2. Market agent cari data: populasi mahasiswa UGM, jumlah coffee shop dalam radius 1km, tren specialty coffee Indonesia
3. Finance agent hitung: modal breakdown (alat espresso ~25jt, sewa 12jt/thn, stok ~5jt, dll), BEP ~bulan 7-9
4. Marketing agent: Instagram-first, partnership dengan organisasi mahasiswa, GMB SEO
5. Risk agent: izin PIRT, NIB, resiko musim ujian (revenue dip)
6. Output: PDF 15-20 halaman

## Scenario 2: Jasa Laundry Kiloan Rumahan

Input:
> "Mau buka laundry kiloan di komplek perumahan Bekasi. Modal 25 juta."

Expected differentiation:
- Market segment: keluarga, pekerja kantoran
- Channel: WhatsApp order + antar-jemput
- Finance: volume-heavy low-margin (berbeda dari coffee shop)
- Risk: regulasi limbah cair, kompetitor dekat

## Scenario 3: Digital Product (SaaS)

Input:
> "Mau bikin SaaS untuk dentist manage appointment + pasien. Modal 150jt."

Expected differentiation:
- Market: B2B (dokter gigi), ~30k klinik di Indonesia
- Finance: SaaS metrics (MRR, CAC, LTV)
- Marketing: content marketing + direct outreach
- Risk: PDPU regulasi kesehatan, PDP UU

## Recording Your Own Demo

```bash
# Start stack
docker compose up -d

# Record terminal + browser
# Recommended: OBS Studio atau asciinema + peek

# Upload ke repo sebagai docs/screenshots/demo.gif
```

## Screenshots

_To be added during Phase 5._

Place screenshots at `docs/screenshots/`:
- `landing.png`
- `intake-chat.png`
- `plan-viewer.png`
- `pdf-sample.pdf`
