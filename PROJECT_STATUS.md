# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 2 — Cloud platform and product architecture  
**Overall status:** Frontend and Render API live; switching to a privacy-first, no-library video-generation workflow

## Product decision: generate, deliver, delete

Narova is a temporary video-generation service, not a content-management platform.

- [x] User confirmed that Narova should return the finished video and retain nothing permanently.
- [x] Permanent user video libraries, project history and saved media are out of scope.
- [ ] Define and implement automatic deletion for every temporary input, intermediate and output.
- [ ] Add expiring job status/download tokens and cleanup for failed, abandoned and completed jobs.
- [ ] Document provider-side retention and disclose third-party processing to users.

## Completed
- [x] React + TypeScript + Vite frontend shell and responsive landing page.
- [x] FastAPI backend foundation with root, health and readiness endpoints.
- [x] Backend health tests and GitHub Actions CI.
- [x] GitHub Pages deployment completed successfully.
- [x] Render API deployed; Render logs confirmed `/health` returned HTTP 200.
- [x] Dedicated Neon project was provisioned during the earlier architecture phase; it is not required for the no-persistence MVP.

## Live services
- **Frontend:** https://mati-tech.github.io/narova/
- **Backend:** https://narova-api.onrender.com
- **Render dashboard:** https://dashboard.render.com/web/srv-dcrlj7fb9u1s73avh84g

The current prompt form is a frontend placeholder. It does not yet create a generation job or call an AI provider.

## Architecture direction
- Frontend: GitHub Pages.
- API and asynchronous worker: Render.
- LLM: provider adapter; begin with a free-tier text model for prompt expansion and scene planning.
- Video generation: provider adapter; compare quality and per-second pricing before selecting the default.
- FFmpeg: compose scenes, audio, subtitles and final MP4.
- Job coordination: short-lived job state/queue with TTL; no durable user/project records.
- Media: process in worker-local temporary space where possible; use temporary object storage only when necessary, with expiry and deletion.
- Delivery: expiring download token/URL; delete output after download or a short maximum retention window.
- Database: no persistent application database required for the MVP. Neon is provisioned but should remain unused until a concrete, user-approved need exists.

## Privacy and deletion requirements
- Do not persist prompts, uploaded source files, generated scenes, audio, video, user profiles or generation history.
- Keep only the minimum job metadata required while a generation is in progress.
- Apply a short TTL to job state and download access.
- Delete temporary files after successful delivery, on failure/cancellation, and through a periodic orphan-cleanup task.
- Ensure cleanup also runs after worker restarts; use TTLs as a second line of defence.
- Do not claim that third-party AI providers delete data unless their current terms/API settings confirm it. Explain provider-side processing and retention clearly.
- Redact prompts, file contents, signed URLs and credentials from logs.

## Remaining work
- [ ] Remove database assumptions from the application design and update Render configuration after verifying no code depends on them.
- [ ] Implement a temporary job lifecycle and bounded background worker.
- [ ] Add temporary upload handling and strict file-size/type limits.
- [ ] Add LLM adapter and prompt-to-storyboard generation.
- [ ] Evaluate real text-to-video providers using fixed quality test prompts.
- [ ] Add FFmpeg assembly, preview and expiring download delivery.
- [ ] Implement deterministic cleanup tests for success, failure, cancellation, timeout and worker restart.
- [ ] Add abuse protection, rate limits and a cost ceiling before public launch.

## Next milestone
Build a working end-to-end vertical slice: prompt → structured scenes → one real AI video provider → FFmpeg output → temporary download → verified deletion. Start with a low-cost provider and make the model replaceable.

## Separate projects
Narova is text/story-to-video. It is not the offline PC application for extracting viral short clips from long videos, and it is not Nova Market.
