# Narova Improvement Backlog

Track work here; mark items complete only after implementation and verification.

## P0 — Foundation and MVP
- [ ] React + TypeScript + Vite frontend.
- [ ] Responsive landing page and application shell.
- [ ] GitHub Pages base path and deployment workflow.
- [ ] FastAPI backend and health/readiness endpoints.
- [ ] Typed API configuration and CORS allowlist.
- [ ] Python linting, formatting and pytest.
- [ ] Frontend linting, typecheck, tests and production build.
- [ ] Supabase Auth integration.
- [ ] SQLAlchemy models and Alembic migrations.
- [ ] Project CRUD with ownership tests.
- [ ] Script/storyboard interface and mock provider.
- [ ] Scene editing UI and persistence.
- [ ] Background job abstraction and progress UI.
- [ ] Storage abstraction and signed URL access.
- [ ] FFmpeg rendering with synthetic test fixtures.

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

## Engineering
- [ ] Threat model auth, uploads, signed URLs and job dispatch.
- [ ] Provider timeout/retry/idempotency tests.
- [ ] Worker monitoring.
- [ ] Backup and recovery docs.
- [ ] End-to-end prompt-to-export tests.
