# Narova AI — Master Plan

## Vision
Narova turns a written idea, story, product brief or script into a video project containing a script, storyboard, scenes, visual assets, narration, captions, soundtrack and exportable video. This is a text/story-to-video product, not a video clipping or repurposing tool.

## Current delivery snapshot
- [x] Phase 0: product direction, architecture and documentation.
- [x] Phase 1 foundation: frontend/backend skeleton, CI and initial tests.
- [x] Frontend deployment: GitHub Pages deployment verified on 2027-01-01.
- [x] Platform decision: Render for API/worker and Neon for PostgreSQL.
- [ ] Phase 2: Neon database connection, schema migrations, authentication and project CRUD.
- [ ] Render API deployment and health verification remain outstanding.

## MVP (P0)
1. Public landing page, authentication and dashboard.
2. Create a project from a text prompt.
3. Generate structured script and scene plan through a replaceable LLM adapter.
4. Edit and save script and scene descriptions.
5. Generate or upload scene images through an image-provider adapter.
6. Generate narration through a TTS adapter.
7. Add captions and optional background audio.
8. Assemble preview/export with FFmpeg.
9. Store project and asset metadata.
10. Track asynchronous job state and progress.
11. Download completed MP4.

## Later scope
P1: text/image-to-video providers, voice/language choices, scene regeneration, timeline editing, transitions and brand presets.
P2: quotas, subscriptions after costs are measured, teams, templates, asset library, admin and operational metrics.

## Architecture
- Frontend: React + TypeScript + Vite, static deployment on GitHub Pages.
- Backend: Python + FastAPI on Render.
- Database: Neon PostgreSQL, accessed through SQLAlchemy 2 and Alembic migrations.
- Database connections: pooled URL for runtime queries; direct/unpooled URL for migrations.
- Authentication: implement and validate identity/session tokens server-side; finalize the concrete auth approach in Phase 2.
- Media: object storage provider to be selected behind a storage abstraction; use short-lived signed URLs.
- Rendering: FFmpeg/ffprobe.
- Long-running work: separate Render background worker, never render inside ordinary API request handlers.
- AI: provider-agnostic adapters for LLM, image, TTS and optional video provider.
- GPU-heavy inference: dedicated GPU provider/service, not a standard Render web service.

## Job flow
Prompt submission creates project/job records. Worker generates script and storyboard. User reviews and approves. Worker creates visual/audio assets, assembles video, uploads output and updates status. Jobs must be resumable or fail with actionable errors; use bounded retries, timeouts and idempotency.

## Initial data model
- users/profiles: application identity and preferences.
- projects: owner, title, prompt, status, aspect ratio, language, timestamps.
- scenes: project, sequence, narration, visual prompt, duration, status.
- assets: owner/project/scene, kind, storage key, MIME type, size and metadata.
- jobs: project, type, status, progress, safe error summary and timestamps.
- generations: job, provider/model, metadata and usage/cost fields when available.

Use UUIDs, foreign keys, indexes and database-enforced ownership constraints where appropriate. The API must authorize every resource operation; never trust a client-supplied owner ID.

## Security and privacy
Keep secrets server-side. Enforce ownership for projects, jobs and assets. Validate uploads, sanitize filenames, use signed URLs, rate-limit expensive endpoints, redact secrets from logs, disclose third-party data transfers and provide deletion workflows. Respect copyright, consent, likeness and provider terms.

## Cost and reliability
Start with deterministic mock providers and a low-cost still-image + motion + narration + captions + FFmpeg workflow. Make full AI video generation optional and explicit. Enforce job/user limits and record provider usage where available. Do not promise unlimited/free generation or guaranteed virality.

## Phases
- Phase 0: foundation, product decisions and documentation.
- Phase 1: runnable frontend/backend skeleton, CI and tests. Frontend Pages deployment is verified; API deployment remains pending.
- Phase 2: Neon PostgreSQL connection, migrations, authentication and project CRUD.
- Phase 3: LLM script/storyboard generation and editable scenes.
- Phase 4: image/TTS adapters and asset storage.
- Phase 5: worker, FFmpeg rendering, captions, preview and download.
- Phase 6: optional video-generation providers.
- Phase 7: quotas, monitoring, security review and production hardening.

A phase is complete only after implementation, relevant tests, docs and verification. Never claim a test or deployment passed unless actually checked.
