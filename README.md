# Narova AI

**Turn your ideas into videos.**

Narova is a planned AI-assisted video creation platform. Its initial product direction is to transform a written idea or story into a structured video project: script, scenes, visual assets, narration, subtitles, and an exportable video.

## Product direction

Narova will be developed in verified, substantial milestones. Each milestone should deliver a coherent set of related changes rather than a sequence of tiny commits.

### Initial architecture

- **Frontend:** React + TypeScript + Vite, deployed as a static site on GitHub Pages.
- **Backend:** Python + FastAPI, deployed on Render.
- **Database and authentication:** Supabase (PostgreSQL and Supabase Auth).
- **Media storage:** Supabase Storage initially, behind a storage abstraction so it can be replaced as video sizes grow.
- **Video processing:** FFmpeg.
- **AI orchestration:** provider-agnostic Python services for script generation, scene planning, text-to-speech, image generation, and optional video generation.
- **Long-running jobs:** background worker/queue design; do not run video rendering inside ordinary API request handlers.

## Current status

The repository foundation is being established. No production application, database, external AI provider, or deployment has been configured yet.

See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) for the implementation roadmap and decisions.

## Development principles

1. Build complete, testable slices of functionality.
2. Group related work into meaningful commits.
3. Run relevant tests and report actual results.
4. Keep secrets out of Git; use environment variables and provider secrets.
5. Keep the platform usable when optional AI providers are unavailable.
6. Never claim a deployment or test succeeded without verifying it.
7. Make cloud costs and user data transfers explicit.

## Planned deployment

- Frontend: GitHub Pages at a custom domain to be selected later.
- API: Render.
- Database/auth/storage: Supabase.
- Worker: Render background worker or a suitable external worker runtime, depending on rendering workload and resource limits.

## License

Not yet selected.