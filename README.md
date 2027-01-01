# Narova AI

**Turn your ideas into videos. Get the finished video. Nothing is kept.**

Narova is a cloud AI video-generation service in development. A user submits an idea or prompt, Narova plans and generates the video, returns a downloadable MP4, then deletes the user's inputs, intermediate assets and output. It is not intended to be a permanent video library or project-management product.

## Live preview

**Frontend:** https://mati-tech.github.io/narova/  
**Backend API:** https://narova-api.onrender.com

## Product principles

1. One simple flow: prompt → generate → download.
2. No permanent accounts, project history, media library or saved prompts in the MVP.
3. Temporary processing data exists only while a job is running or the user is downloading the result.
4. Automatic cleanup on success, failure, cancellation and timeout.
5. Provider-agnostic AI adapters so video models can be replaced as quality and pricing change.
6. Show estimated generation cost/credits before starting; enforce a hard spend limit.

## Current implementation

- Responsive React + TypeScript + Vite landing page.
- FastAPI backend foundation with health/readiness endpoints.
- GitHub Pages frontend deployment verified successful.
- Render API service live; `/health` returned HTTP 200.

The prompt form is currently a frontend placeholder. Video generation, job handling, temporary delivery and deletion are not implemented yet.

## Architecture

- **Frontend:** React + TypeScript + Vite on GitHub Pages.
- **API and worker:** Python + FastAPI and a separate Render background worker.
- **LLM:** provider adapter for prompt understanding, script writing and scene planning.
- **Video generation:** provider adapter for real text-to-video/image-to-video models.
- **Assembly:** FFmpeg/ffprobe for joining scenes, audio, subtitles and final MP4.
- **Job state:** short-lived queue/status data with TTL; no permanent application records.
- **Media:** worker-local temporary files by default; temporary object storage only if required for large-file delivery.
- **Database:** not required for the no-persistence MVP. A Neon project was provisioned earlier but should not be used to store user or generation data.

## Temporary processing and deletion

The worker may temporarily hold inputs and intermediate files to complete a generation. These are not retained as user content. The service must delete them after delivery or when a job fails, is cancelled or expires. Temporary job records and download access must expire automatically. Provider-side retention is governed by each AI provider's terms and must be disclosed separately.

## Project tracking

- [Master plan](docs/MASTER_PLAN.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Current status](PROJECT_STATUS.md)
- [Improvement backlog](improvement.md)
- [Agent engineering instructions](AGENT.md)

## Development principles

- Group related work into meaningful commits.
- Keep secrets server-side and out of browser bundles.
- Test actual deletion paths, not just successful generation.
- Do not promise unlimited/free generation or guaranteed virality.
- Never claim a deployment, integration or test succeeded without verifying it.
