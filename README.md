# Narova AI

**Turn your ideas into videos. Get the finished video. Nothing is kept.**

Narova is a cloud AI video-generation service in development. A user submits an idea or prompt, Narova plans and generates a 30-second video, returns a downloadable MP4, then deletes Narova-controlled temporary inputs, intermediate assets and output.

## Current target

- 30-second finished video.
- Maximum quality available from a genuinely free provider.
- Strict AI generation budget: **$0 per video**.
- No paid fallback, automatic credit purchase or hidden billing.
- No permanent user accounts, prompt history, project library or saved media.

Maximum quality is a goal within free model limits, not a promise that free models match premium commercial services.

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

- Responsive React + TypeScript + Vite studio deployed on GitHub Pages.
- Studio submits prompts and aspect ratio to the API, checks provider readiness without browser caching, polls job progress without stale status, supports cancellation and offers the temporary MP4 download. A readiness recheck is available if the provider state changes.
- FastAPI backend foundation with health/readiness and provider status endpoints; API responses carrying ephemeral status are marked `Cache-Control: no-store, private` and `Pragma: no-cache`.
- GitHub Pages frontend and Render API deployed; frontend Pages build/deploy passed.
- Render smoke workflow verified API health, FFmpeg, ffprobe, GitHub Pages CORS, no-store headers, and safe rejection of `POST /jobs` while the provider gate is off.
- Agnes Video 2.5 Flash adapter with bounded asynchronous polling, backoff and no retry of ambiguous create requests.
- User confirmed Agnes default/free account access and shared Support's confirmation that Flash is temporarily $0 for eligible default users. The replacement key was used in one controlled test: Narova accepted the job, but Agnes returned HTTP 503 before a clip was completed. No final video was produced and no automatic retry was made. The provider gate was returned to `AGNES_FREE_ACCESS_CONFIRMED=false` immediately after the failed attempt.
- Process-local ephemeral job store with prompt validation, lifecycle transitions, cancellation, terminal prompt clearing and TTL cleanup.
- Secure per-job temporary workspace with restrictive permissions, safe child paths, size-limit checks and idempotent deletion.
- Deterministic three-scene storyboard planner (3 × 10 seconds) with continuity instructions and no external LLM/API cost.
- Sequential multi-clip orchestration, bounded public-HTTPS clip downloads with DNS/private-address checks, and automatic 30-second MP4 assembly.
- Short-lived MP4 artifact registry and download endpoint: five-minute TTL, cleanup after download, periodic expiry sweep and shutdown cleanup.
- FFmpeg/ffprobe assembly module for a 30-second H.264 MP4 in landscape, portrait or square format, with bounded clip count, input/output sizes, processing timeouts, safe filenames and stream validation.
- Render's native runtime already provides FFmpeg and ffprobe; no extra system package or paid service is required.
- Job API contract added: create/status/cancel routes, validation, safe public status schema and structured errors.
- Automated tests cover path traversal, SSRF protections, file-size limits, provider polling, storyboard orchestration, MP4 assembly, artifact expiry and download cleanup.
- Bounded in-process job executor is wired to the full media pipeline: one active job, one queued job, progress updates, 25-minute timeout, cancellation and sanitized failures.
- First real 30-second integration attempt reached Agnes but failed with HTTP 401 (API key rejected); no video was generated. The executor and frontend now report safe, actionable provider error codes.
- Frontend provider-error messaging passed the TypeScript/Vite build and GitHub Pages deployment.
- Job creation returns HTTP 503 while the verified-free provider gate is off; it creates no job and makes no provider request. Once the exact Agnes Flash $0 entitlement is confirmed, the API can accept real jobs without another architecture change.
- Automated tests cover provider gates, clip durations, storyboard planning, sequential generation, secure downloads, ephemeral job lifecycle, artifact delivery and media assembly. CI results are tracked in [Project Status](PROJECT_STATUS.md).

The job store, executor queue and artifact registry are process-local and not durable. Their state is lost on a Render restart. Startup removes orphaned temporary job directories from the previous process. The full generation, download and cleanup pipeline is wired; job creation is disabled again after one controlled provider request returned HTTP 503. The new key is configured in Render and has been used by the backend; the prior HTTP 401 has changed to HTTP 503, but no video was completed. No automatic create retry is allowed. Check Agnes usage/request records before another attempt.

## Provider plan and billing safety

- **Video candidate:** `agnes-video-2.5-flash`, 720P, 4–12 seconds per clip. The public Agnes model reference describes a limited-time $0/second promotion, but that is not proof of the active API key's entitlement or a guaranteed free quota.
- **Safety gate:** `AGNES_FREE_ACCESS_CONFIRMED=false` in Render. User confirmed default-user access; Agnes Support says Flash is temporarily $0 for default users, subject to dynamic RPM limits. Agent Plan usage is billed at list price using Plan Credits. One controlled create request with the replacement key reached Agnes but returned HTTP 503, and no video was completed. The gate is closed again. Check account usage records and quota before another attempt. Agnes documents HTTP 401 for invalid/deleted/malformed keys, HTTP 402 for insufficient balance or quota, and HTTP 5xx for temporary service/upstream failures.
- **Paid model excluded:** Agnes Video 2.5 standard has an official published 720P list price of $0.025/second.
- **Storyboard:** generated locally by deterministic rules; no LLM API key or text-model spend is needed for the initial product.
- **Assembly:** FFmpeg/ffprobe for joining clips, audio and captions into a 30-second MP4.

A 30-second result requires multiple clips because Flash accepts at most 12 seconds per request. Free/default API limits may be dynamic; there is no verified guaranteed daily allowance yet.

## API contract

- `GET /health`: API process health.
- `GET /ready`: distinguishes API availability from generation readiness and reports whether FFmpeg/ffprobe are installed. The Render smoke workflow checks these fields and CORS.
- `GET /providers/status`: reports the Agnes zero-cost safety gate.
- `POST /jobs`: validates the prompt and aspect ratio; returns 503 while the $0 provider gate is off, otherwise queues a bounded generation job.
- `GET /jobs/{job_id}`: returns short-lived job metadata without the prompt, plus a download URL only when a completed artifact exists.
- `GET /jobs/{job_id}/download`: streams the completed MP4 and deletes its workspace after delivery.
- `DELETE /jobs/{job_id}`: cancels an active ephemeral job and clears its prompt.

The execution path is implemented, but real generation is intentionally locked until the provider account is verified as eligible default-user access with a current $0 model price/quota and the new API key authenticates. Agnes Support confirmed the conditional free offer and clarified Agent Plan billing. The replacement key is configured in Render but has not been tested; no auth-only endpoint is documented. The workflow requires explicit manual confirmation before any future live video test.

## Architecture and hosting

- Frontend: React + TypeScript + Vite on GitHub Pages.
- API: FastAPI on existing Render free web service, subject to sleep and resource limits.
- Long-running generation: prototype carefully within verified free hosting limits; do not assume Render background workers or queue services are free.
- No persistent database or permanent media bucket is required.
- Temporary files only; use expiring job state and download access.

## Temporary processing and deletion

The service may temporarily process prompts, provider results and intermediate assets. It must delete Narova-controlled data after delivery or when a job fails, is cancelled or expires. Provider-side retention is governed by each AI provider's terms and must be disclosed separately.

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
- Never fall back to a paid model or automatically buy credits.
- Test actual deletion paths, not just successful generation.
- Do not promise unlimited generation, premium quality from free models or guaranteed virality.
- Never claim a deployment, integration or test succeeded without verifying it.

## Provider references

- [Agnes Video 2.5 API and published billing](https://agnes-ai.com/en/docs/agnes-video-25)
- [Agnes model reference](https://github.com/AgnesAI-Labs/skills/blob/main/agnes-ai-models/references/model_catalog.md)
- [Agnes plan and quota rules](https://agnes-ai.com/zh-Hans/docs/tokenplan)
