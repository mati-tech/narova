# Narova AI

**Turn your ideas into videos. Get the finished video. Nothing is kept.**

Narova is a cloud AI video-generation service in development. A user submits an idea or prompt, Narova plans and generates a 30-second video, returns a downloadable MP4, then deletes Narova-controlled temporary inputs, intermediate assets and output.

## Current target

- 30-second finished video.
- Maximum quality available from a genuinely free model.
- Strict AI generation budget: **$0 per video**.
- No paid fallback, automatic credit purchase or hidden billing.
- No permanent user accounts, prompt history, project library or saved media.

Maximum quality is a goal within the free quota/model limits, not a promise that free models match premium commercial services.

## Live preview

**Frontend:** https://mati-tech.github.io/narova/  
**Backend API:** https://narova-api.onrender.com

## Product principles

1. One simple flow: prompt → generate → download.
2. No permanent accounts, project history, media library or saved prompts in the MVP.
3. Temporary processing data exists only while a job is running or the user is downloading the result.
4. Automatic cleanup on success, failure, cancellation and timeout.
5. Provider-agnostic AI adapters.
6. Hard-zero generation cost: reject paid models and unknown/unverified billing; never silently fall back to a paid provider.

## Current implementation

- Responsive React + TypeScript + Vite landing page.
- FastAPI backend foundation with health/readiness endpoints.
- GitHub Pages frontend deployment verified successful.
- Render API service live; `/health` returned HTTP 200.

The prompt form is currently a frontend placeholder. Video generation, job handling, temporary delivery and deletion are not implemented yet.

## Provider plan

- **LLM:** a free-tier text model for prompt understanding, script writing and scene planning.
- **Video candidate:** Agnes AI free/default video access, but only after verifying that the exact model/API call has zero charge and usable quota.
- **Paid Agnes models:** Agnes Video 2.5 is excluded from the $0 configuration because its published API pricing is paid.
- **Manual benchmark:** Google Flow offers daily consumer credits, but this is not a Narova API integration entitlement.
- **Open-weight alternative:** Wan models can be self-hosted, but need GPU compute; only consider a genuinely free GPU runtime.
- **Assembly:** FFmpeg/ffprobe for joining short clips, audio and captions into a 30-second MP4.

## Architecture and hosting

- Frontend: React + TypeScript + Vite on GitHub Pages.
- API: FastAPI on existing Render free web service, subject to sleep and resource limits.
- Long-running generation: prototype carefully within verified free hosting limits; do not assume Render background workers or queue services are free.
- No persistent database or permanent media bucket is required.
- Temporary files only; use expiring job state and download access.

## Temporary processing and deletion

The service may temporarily process prompts, provider results and intermediate files. It must delete Narova-controlled data after delivery or when a job fails, is cancelled or expires. Provider-side retention is governed by each AI provider's terms and must be disclosed separately.

## Project tracking

- [Master plan](docs/MASTER_PLAN.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Current status](PROJECT_STATUS.md)
- [Improvement backlog](improvement.md)
- [Agent engineering instructions](AGENT.md)

## Development principles

- Group related work into meaningful commits.
- Keep secrets server-side and out of browser bundles.
- Enforce a $0 hard spend ceiling in code and configuration.
- Test actual deletion paths, not just successful generation.
- Do not promise unlimited generation, premium quality from free models or guaranteed virality.
- Never claim a deployment, integration or test succeeded without verifying it.
