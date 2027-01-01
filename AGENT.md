# Narova — Agent Engineering Instructions

## Mission
Build Narova as a reliable AI-assisted text-to-video platform. Follow docs/MASTER_PLAN.md and keep documentation synchronized.

## Required workflow
1. Inspect repository, branch, recent commits and conventions before editing.
2. Read README.md, docs/MASTER_PLAN.md, PROJECT_STATUS.md and improvement.md before each task.
3. Deliver complete, coherent milestones. Do not commit trivial one-line changes independently.
4. Group implementation, tests, configuration and documentation in meaningful commits.
5. Run relevant formatters, linters, tests and builds before committing. Report anything not run.
6. Update PROJECT_STATUS.md, improvement.md and CHANGELOG.md in the same milestone commit.
7. Preserve existing work; never overwrite or remove it without inspection.
8. Never claim tests, migrations, deployments or provider calls succeeded unless verified.

## Architecture
- React + TypeScript + Vite frontend on GitHub Pages.
- Python + FastAPI API on Render.
- Neon PostgreSQL for application data; use pooled connections for normal API traffic and direct connections for schema migrations.
- Separate Render background worker for long-running generation/rendering jobs.
- Keep media storage behind an adapter; choose and configure an object-storage provider before implementing uploads.
- FFmpeg/ffprobe for media.
- Replaceable LLM, image, TTS and optional video provider adapters.
- Dedicated GPU runtime for GPU-heavy inference; do not assume standard Render services provide GPUs.

## Quality
Use typed interfaces, explicit errors, Pydantic/Zod validation, database migrations and tests for validation, ownership, job transitions and failure paths. Keep local development reproducible.

## Security
Keep database credentials and provider secrets server-side. Enforce owner-scoped access in the API and database, use short-lived signed asset URLs, validate uploads, rate-limit expensive generation and redact secrets from logs. Never expose database URLs or privileged credentials in frontend code.

## Commit policy
Use descriptive conventional commits. A commit should represent a meaningful unit of work, preferably a complete feature slice with tests and docs. Avoid micro-commits for tiny fragments of unfinished features.
