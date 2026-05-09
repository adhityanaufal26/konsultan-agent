# Contributing to PlanMate AI

Makasih udah tertarik kontribusi! 🙏

## Getting Started

1. Fork repo, clone ke lokal
2. Copy `.env.example` ke `.env`, isi API key yang dibutuhkan
3. Jalankan `docker compose up` untuk spin up stack lengkap
4. Backend di http://localhost:8000, frontend di http://localhost:3000

## Development Workflow

### Branching
- `main` — stable, deployable
- `feat/<nama-fitur>` — fitur baru
- `fix/<nama-bug>` — bug fix
- `docs/<topik>` — update dokumentasi

### Commit Convention
Pakai [Conventional Commits](https://www.conventionalcommits.org/):
```
feat: add risk agent with regulatory search
fix: handle empty market research response
docs: update architecture diagram
test: add unit test for finance calculator
chore: bump langgraph to 0.2.x
```

### Pull Request Checklist
- [ ] Code passes `ruff check` dan `mypy` (backend)
- [ ] Code passes `npm run lint` dan `tsc --noEmit` (frontend)
- [ ] Test baru ditambahkan untuk fitur/fix
- [ ] `pytest` dan `npm run test` hijau semua
- [ ] Dokumentasi di-update kalau perlu

## Area yang Butuh Bantuan

- 🇮🇩 **Prompt engineering** untuk Bahasa Indonesia (UMKM-specific vocab)
- 📊 **Seed data RAG** — regulasi OJK, BPS, template NIB
- 🧪 **E2E tests** (Playwright)
- 🎨 **UI/UX improvements** di frontend
- 📱 **Mobile responsive** tuning

## Code of Conduct

Be kind. Be constructive. No harassment, discrimination, or personal attacks.

## Questions?

Buka [GitHub Discussions](https://github.com/adhityanaufal26/bot-manage-money/discussions) atau issue.
