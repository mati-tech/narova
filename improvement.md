# Narova Improvement Backlog

## P0 — Foundation and MVP
- [x] React + TypeScript + Vite frontend shell.
- [x] Responsive landing page and application shell.
- [x] GitHub Pages deployment workflow.
- [x] FastAPI backend and health/readiness endpoints.
- [x] CORS configuration from environment.
- [x] Backend lint/test configuration and health tests.
- [x] Backend CI workflow.
- [x] Render Blueprint for API service.
- [x] Inspect first hosted CI failures and fix the reported TypeScript/Ruff issues.
- [ ] Commit npm lockfile and switch frontend CI to `npm ci`.
- [ ] Verify frontend typecheck and production build on GitHub Actions.
- [ ] Verify backend Ruff and pytest on GitHub Actions.
- [ ] Configure GitHub Pages source and custom domain.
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
