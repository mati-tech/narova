# Narova AI

**Turn your ideas into videos.**

Narova is an AI-assisted video creation platform in development. Its goal is to transform a written idea, story or product brief into a structured video project: script, scenes, visual assets, narration, subtitles and an exportable video.

## Live preview

**Frontend:** https://mati-tech.github.io/narova/

**Backend API:** https://narova-api.onrender.com

## Current implementation

- Responsive React + TypeScript + Vite landing page.
- FastAPI backend foundation with system health and readiness endpoints.
- Backend health tests and GitHub Actions CI workflow.
- GitHub Pages frontend deployment verified successful.
- Dedicated Neon PostgreSQL project created in Frankfurt.
- Render API service created; first deployment was in progress at the last status check.

The prompt form is currently a frontend placeholder. It does not yet create or save a project, and AI generation is not connected.

## Architecture

- **Frontend:** React + TypeScript + Vite, deployed as a static site on GitHub Pages.
- **Backend:** Python + FastAPI, deployed on Render.
- **Database:** Neon PostgreSQL. Use pooled connections for application traffic and a direct connection for migrations.
- **Authentication:** to be implemented with server-side identity/session validation; the provider and exact approach will be finalized in Phase 2.
- **Media storage:** provider to be selected; integrate through a storage abstraction and short-lived signed URLs.
- **Video processing:** FFmpeg/ffprobe.
- **AI orchestration:** provider-agnostic services for script generation, scene planning, text-to-speech, image generation and optional video generation.
- **Long-running jobs:** a separate Render background worker; video rendering must not run inside ordinary API requests.
- **GPU inference:** use a dedicated GPU service/provider when required.

## Project tracking

- [Master plan](docs/MASTER_PLAN.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Current status](PROJECT_STATUS.md)
- [Improvement backlog](improvement.md)
- [Agent engineering instructions](AGENT.md)

## Development principles

1. Build complete, testable slices of functionality.
2. Group related work into meaningful commits, not one-line micro-commits.
3. Run relevant tests and report actual results.
4. Keep secrets out of Git and browser bundles.
5. Keep optional AI providers replaceable.
6. Make cloud costs and user data transfers explicit.
7. Never claim a deployment or test succeeded without verifying it.

## Deployment status

- **GitHub Pages:** frontend deployment verified successful.
- **Render:** `narova-api` service created in Frankfurt; first deployment was in progress at the latest check.
- **Neon:** dedicated PostgreSQL 17 project and default branch created in Frankfurt. The Render service still needs its pooled and direct database connection secrets.

The frontend is a deployed landing-page foundation, not a functioning video-generation application. No AI provider credentials, authentication flow, project CRUD or media storage integration have been configured yet.
