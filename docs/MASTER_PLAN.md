# Narova AI — Master Plan

## Vision

Narova turns a user's idea into a real AI-generated video. The user submits a prompt, receives a finished MP4, and Narova deletes all user content and temporary assets. This is not a video library, editor workspace or long-video clipping application.

## Non-negotiable product requirements

- Simple flow: prompt → generate → download.
- No permanent user accounts, prompt history, project library or saved videos in the MVP.
- No permanent storage of uploads, scripts, images, audio or generated videos.
- Temporary processing data is deleted after delivery or on failure, cancellation or expiry.
- Minimal job state and download tokens expire automatically.
- The service must show/limit estimated generation cost before starting.
- External AI provider data retention must be reviewed and disclosed; Narova cannot promise deletion inside a provider's systems.

## Delivery snapshot

- [x] Phase 0: product direction, architecture and documentation.
- [x] Phase 1 foundation: frontend/backend skeleton, CI and initial tests.
- [x] GitHub Pages frontend deployment verified.
- [x] Render API deployment and `/health` verification.
- [x] User confirmed no permanent storage/library/history.
- [ ] Phase 2: temporary job lifecycle, queue, limits and cleanup.
- [ ] Phase 3: LLM prompt-to-script/storyboard adapter.
- [ ] Phase 4: real video-generation provider integration.
- [ ] Phase 5: FFmpeg composition, download and deletion verification.
- [ ] Phase 6: cost controls, abuse protection and production hardening.

## MVP workflow

1. User enters a text prompt and selects duration, aspect ratio and quality.
2. API validates the request, estimates cost and creates a short-lived job token.
3. Worker asks an LLM to produce a compact script and scene plan.
4. Video provider generates moving scenes (text-to-video or image-to-video).
5. Optional TTS/audio provider creates narration or sound if needed.
6. FFmpeg assembles the scenes, audio and captions into a final MP4.
7. User downloads the MP4 through an expiring endpoint.
8. Narova deletes all inputs, intermediate files, output files and job state.

## AI provider strategy

### LLM (planning, not video rendering)
- Start with a free-tier text model for development, such as a suitable Gemini Flash free-tier model or OpenRouter free model.
- Keep an LLM adapter so model IDs can change without rewriting the app.
- LLM usage is usually a much smaller cost than video generation.
- Free API quotas are rate-limited and may change; don't make production availability depend on a free tier.

### Real video generation
- Integrate one provider first, behind a common interface.
- Evaluate quality using the same fixed prompts, shot types and output settings.
- Compare realism, motion consistency, prompt adherence, duration, resolution, native audio, watermarking, API availability, commercial rights, data policy and price.
- Keep a second provider as a fallback only after the first path works end-to-end.
- Don't describe slideshow/image-pan output as full text-to-video generation.

### Video composition
- Use FFmpeg for clip sequencing, transitions, subtitles, voice and sound mixing.
- Do not generate every pixel locally on Render; use an external video model API.
- Do not promise unlimited/free generation.

## Cost-control design

- Display an estimate before generation.
- Set maximum duration, resolution and scene count per request.
- Set a hard per-job and daily provider-spend ceiling.
- Limit retries; require a new user action before expensive regeneration.
- Record only transient usage totals while a job is active; do not retain user content.
- Measure real provider costs before adding subscriptions or public quotas.

## Temporary data lifecycle

- Job state: short TTL, no permanent database row.
- Worker files: isolated temporary directory per job.
- Output: stream to the user where possible; otherwise use temporary storage with a short expiry.
- Delete on download, failure, cancellation and timeout.
- Run periodic orphan cleanup and cleanup after worker restart.
- Make deletion idempotent and test every exit path.
- Avoid raw prompt/media logging.

## Architecture

- Frontend: React + TypeScript + Vite on GitHub Pages.
- API: FastAPI on Render.
- Worker: separate Render background worker for long-running jobs.
- Queue/status: short-lived queue and TTL-backed state; no permanent project database.
- LLM/video/TTS: provider-agnostic adapters.
- Assembly: FFmpeg/ffprobe.
- Temporary media: worker-local files by default; temporary object storage only if needed for reliable download.
- Neon PostgreSQL: provisioned earlier, but not required by the no-persistence MVP. Do not use it for user media, prompts or history.

## Phases

- **Phase 0 — Product definition:** completed.
- **Phase 1 — Cloud foundation:** completed (frontend Pages and Render API health verified).
- **Phase 2 — Ephemeral job system:** queue, status token, upload validation, worker, TTL and cleanup.
- **Phase 3 — LLM planning:** prompt normalization, script, storyboard and scene prompts.
- **Phase 4 — Video model integration:** real video API, provider comparison and quality tests.
- **Phase 5 — Final video delivery:** FFmpeg, download endpoint, deletion and recovery tests.
- **Phase 6 — Launch readiness:** spend limits, rate limiting, abuse prevention, privacy disclosures and monitoring.

A phase is complete only after implementation, tests, documentation and verification. Keep Narova separate from the offline long-video clipping project and Nova Market.
