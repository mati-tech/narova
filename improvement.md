# Narova Improvement Backlog

This backlog tracks the cloud-based text/story-to-video product. It does not include the separate offline long-video clipping application.

## P0 — Foundation and MVP

### Completed
- [x] React + TypeScript + Vite frontend shell and responsive landing page.
- [x] FastAPI backend with health/readiness endpoints and environment-based CORS.
- [x] Backend lint/test configuration and health tests.
- [x] Backend CI workflow; hosted checks passed on commit `63e12ab`.
- [x] Render Blueprint for the API service.
- [x] Fix initial frontend TypeScript and backend Ruff failures.
- [x] Frontend typecheck and production build passed.
- [x] GitHub Pages deployment verified successfully (workflow run [#53107686047](https://github.com/mati-tech/narova/actions/runs/53107686047)).
- [x] Select Render for the API/worker platform and Neon for PostgreSQL.
- [x] Keep project status, architecture and delivery notes in Markdown.

### Next — platform foundation
- [ ] Generate and commit `frontend/package-lock.json`; switch CI to `npm ci`.
- [ ] Create a dedicated Neon project for Narova.
- [ ] Configure pooled runtime and direct migration connection strings in Render secrets.
- [ ] Design PostgreSQL schema and Alembic migrations.
- [ ] Implement authentication and owner-scoped project CRUD with tests.
- [ ] Deploy the FastAPI service to Render and verify `/health`.
- [ ] Configure environment variables and CORS for the deployed frontend/API.
- [ ] Select object storage and implement the storage adapter.
- [ ] Add dashboard and project creation flow; connect the prompt form to the API.

### Video creation workflow
- [ ] Script/storyboard interface and provider abstraction.
- [ ] Structured LLM output validation and editable scene persistence.
- [ ] Scene image generation/upload and asset storage.
- [ ] TTS narration and audio asset management.
- [ ] Background job abstraction, status transitions and progress UI.
- [ ] FFmpeg rendering using synthetic fixtures.
- [ ] Preview, export and secure download flow.

## P1 — Generation quality
- [ ] Real LLM adapters with schema validation and bounded retries.
- [ ] Image generation adapter.
- [ ] Text-to-speech adapter.
- [ ] Caption styling and subtitle generation.
- [ ] Transitions, audio mixing and aspect-ratio presets.
- [ ] Optional image-to-video/text-to-video adapter.
- [ ] Usage and cost tracking.

## P2 — SaaS readiness
- [ ] Quotas and abuse protection.
- [ ] Billing after generation economics are measured.
- [ ] Admin observability and operational metrics.
- [ ] Data export and project deletion.
- [ ] Team/workspace support if validated.
- [ ] Security, privacy and provider data-transfer review.
