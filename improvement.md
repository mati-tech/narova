# Narova Improvement Backlog

## P0 — Foundation and MVP
- [x] React + TypeScript + Vite frontend shell.
- [x] Responsive landing page and application shell.
- [x] FastAPI backend and health/readiness endpoints.
- [x] CORS configuration from environment.
- [x] Backend lint/test configuration and health tests.
- [x] Backend CI workflow; hosted checks passed on commit 63e12ab.
- [x] Render Blueprint for API service.
- [x] Fix initial frontend TypeScript and backend Ruff failures.
- [x] Frontend typecheck and production build passed.
- [x] Update Pages workflow to attempt automatic Pages enablement.
- [ ] Verify GitHub Pages deployment.
- [ ] Commit npm lockfile and switch CI to `npm ci`.
- [ ] Configure custom domain if desired.
- [ ] Supabase Auth integration.
- [ ] SQLAlchemy models and Alembic migrations.
- [ ] Project CRUD with ownership tests.
- [ ] Script/storyboard interface and provider abstraction.
- [ ] Scene editing and persistence.
- [ ] Background job abstraction and progress UI.
- [ ] Storage abstraction and signed URL access.
- [ ] FFmpeg rendering with synthetic fixtures.

## P1 — Generation quality
- [ ] Real LLM adapters and structured output validation.
- [ ] Image generation adapter.
- [ ] Text-to-speech adapter.
- [ ] Caption styling and subtitle generation.
- [ ] Transitions, audio mixing and aspect-ratio presets.
- [ ] Optional image-to-video/text-to-video adapter.
- [ ] Usage and cost tracking.

## P2 — SaaS readiness
- [ ] Quotas and abuse protection.
- [ ] Billing after generation economics are measured.
- [ ] Admin observability.
- [ ] Data export and project deletion.
- [ ] Team/workspace support if validated.
