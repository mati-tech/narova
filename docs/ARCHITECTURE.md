# Narova Architecture

## Product contract

Narova generates a 30-second video, delivers it to the user, and deletes all Narova-controlled temporary content. The generation budget is strictly $0 per video. The quality target is the best quality available within genuinely free model access and quotas; it is not a promise of premium-commercial quality. No permanent user account, prompt history, project library, media archive or generation history is required for the MVP.

## High-level flow

```mermaid
flowchart TD
  U[User] --> FE[React frontend on GitHub Pages]
  FE --> API[FastAPI on Render free service]
  API --> GUARD[Zero-cost and quota guard]
  GUARD --> JOB[Short-lived job state]
  JOB --> SB[Local deterministic storyboard]
  SB --> VID[Verified free video API]
  VID --> CLIPS[Temporary generated clips]
  CLIPS --> FF[FFmpeg assembly]
  FF --> TMP[Temporary 30-second MP4]
  TMP --> D[Expiring download response]
  D --> U
  TMP --> CLEAN[Delete all Narova temporary data]
  CLEAN --> JOB
```

## Components

- **Browser:** prompt/aspect-ratio input, provider readiness, progress polling, cancellation and final download. It never receives provider API keys and stores no prompt history.
- **API:** validates requests, checks zero-cost eligibility and media-tool availability, enqueues bounded jobs, and exposes status/cancel/download endpoints.
- **Job state:** minimum transient status/progress only, with a 30-minute TTL; no durable user/project records.
- **Executor:** one active job and one queued job per Render process; 25-minute hard execution timeout, progress updates, cancellation and sanitized failures. No durable queue or paid worker is used.
- **Storyboard planner:** deterministic local planner creates three 10-second scenes and continuity instructions without calling an LLM or consuming API credits.
- **Video adapter:** creates and polls real moving scenes using only a video model/API confirmed to be free for the configured account. Polling has a bounded timeout/backoff; ambiguous create submissions are never retried.
- **FFmpeg:** implemented assembly module joins 1–10 clips into a 30-second H.264 MP4 in landscape (1280×720), portrait (720×1280) or square (720×720); preserves audio only when all clips expose audio. Enforces per-job workspace paths, 200 MB total input, 250 MB output, 180-second assembly timeout and ffprobe validation. Captions and soundtrack generation remain future work.
- **Temporary workspace:** private per-job temporary directory, restrictive permissions, safe path construction, bounded size and idempotent deletion on all exit paths.
- **Downloader:** fetches provider clips only from public HTTPS hosts, rejects redirects/private IPs, enforces content type and per-clip byte limits, then validates the media with ffprobe.
- **Orchestrator:** creates three 10-second scenes sequentially, downloads them into the job workspace and assembles the final MP4. Failure/cancellation deletes the workspace; success returns it to the caller for delivery.
- **Delivery:** process-local artifact registry with a five-minute TTL; `GET /jobs/{job_id}/download` streams the MP4 and deletes the workspace afterward. A periodic sweeper and application shutdown clean up expired artifacts.

## Current API contract

- `GET /health`: API process health only.
- `GET /ready`: reports API and generation readiness separately, including FFmpeg/ffprobe availability. The Render smoke workflow verifies these checks and CORS from the Pages origin.
- `GET /providers/status`: reports the Agnes allowlist and explicit free-access gate.
- `POST /jobs`: validates prompt/aspect ratio and returns 503 while the verified-$0 provider gate is closed. When enabled, it creates a short-lived job and queues it in the bounded executor.
- `GET /jobs/{job_id}`: returns status metadata only; never returns the prompt. Adds a download URL only when a completed artifact is registered.
- `GET /jobs/{job_id}/download`: streams a completed MP4 and removes the workspace after response delivery.
- `DELETE /jobs/{job_id}`: cancels active/queued work, waits for local cleanup and clears its prompt.
- Job metadata is process-local, expires after 30 minutes by default and is lost on Render restart. This is a prototype lifecycle store, not durable queue infrastructure.
- Temporary workspaces are created under the operating system temp directory with private permissions; path traversal and symlink roots are rejected. The executor must call cleanup in a finally block and enforce an explicit byte ceiling.
- Completed artifacts remain process-local for five minutes by default. Download, expiry sweep or application shutdown deletes the whole workspace. Startup removes orphaned `job-*` directories left by a previous process. This cleanup assumes the current single-worker Render service; a multi-worker deployment needs coordinated cleanup and shared state.
- `app.media.assemble_video` runs FFmpeg with argument arrays (never a shell), from the job workspace, uses one encoding thread for the 512 MB free instance, and validates all clips and the resulting MP4 with ffprobe. The caller still owns workspace cleanup. Render's native runtime includes FFmpeg and ffprobe, so the service does not need a separate system-package installation.

**Important:** Job creation is intentionally disabled. The storyboard, provider adapter, downloader, assembler and delivery components exist, but the bounded executor is not yet connected to `POST /jobs`. Do not mark generation ready until that wiring, cancellation, timeout, restart handling and cleanup have been implemented and tested. Do not mark generation ready until a bounded executor, cancellation, timeout, restart handling and cleanup have been implemented and tested.

## Locked generation profile

- Final output duration: 30 seconds.
- Quality: highest resolution/quality supported by the selected free entitlement.
- Output format: MP4 (H.264/AAC where practical).
- Scene plan: split 30 seconds into provider-supported short shots, then assemble with FFmpeg. Scene lengths must follow the actual free model's supported duration.
- Cost: $0.00 hard ceiling. If any step would charge money or price is unknown, fail closed.
- No automatic paid fallback, credit purchase, auto-reload or paid retry.

## Provider selection and current gate

### Agnes Video 2.5 Flash candidate

- Candidate model ID: `agnes-video-2.5-flash`, 720P, 4–12 seconds per clip.
- The public Agnes model reference describes a limited-time $0/second promotion for Flash; it does not prove that the configured API key has the promotion or that a guaranteed free daily quota exists.
- Official standard Agnes Video 2.5 documentation publishes 720P at $0.025/second. This standard model must remain excluded.
- Free/default video RPM is described as dynamic. Rate limits are not the same as a free usage allowance.
- Runtime gate `AGNES_FREE_ACCESS_CONFIRMED` must remain false until the Agnes account console confirms exact zero charge for the API key/model and confirms no paid credits or fallback billing path can be used.
- Do not submit a generation request until that verification is complete.

API flow for the candidate:
1. `POST /v1/videos` with model, prompt, mode, seconds, size, aspect ratio and `n=1`.
2. Store the returned `video_id` only in short-lived job state.
3. Poll `GET /agnesapi?video_id=...&model_name=agnes-video-2.5-flash` with bounded polling/backoff.
4. Accept only a completed task with a valid HTTPS result URL.
5. Download into the per-job temporary workspace, assemble, deliver and delete.

References:
- [Agnes Video 2.5 official API and billing](https://agnes-ai.com/en/docs/agnes-video-25)
- [Agnes public model reference](https://github.com/AgnesAI-Labs/skills/blob/main/agnes-ai-models/references/model_catalog.md)
- [Agnes plan and quota rules](https://agnes-ai.com/zh-Hans/docs/tokenplan)

### LLM and optional media models

Use an LLM or image model only after the active account confirms zero-cost access and quota. Keep each adapter separate. Never infer free entitlement from a generic marketing page or from the absence of a payment card.

## Zero-cost guard

- Global configured maximum spend is exactly USD 0.00.
- Provider allowlist contains only models verified as free for the active account and API route.
- Reject paid model IDs, paid credit paths, unknown pricing and unverified quota.
- No payment method, auto top-up or paid fallback should be configured.
- Before a job starts, verify expected charge is exactly zero; if pricing cannot be established, reject.
- Cap output duration at 30 seconds, scene count, concurrency, retries, input size and generation time.
- Do not automatically regenerate low-quality scenes: retries consume quota and can trigger billing on misconfigured providers.
- If quota is exhausted, return a friendly wait/try-later response.
- Track transient usage counts only; delete job usage metadata at expiry.

## Hosting constraints

- GitHub Pages serves the static frontend.
- Existing Render free web service can host a lightweight API, subject to free-plan sleep/resource limitations.
- Do not assume a Render background worker, paid queue or persistent disk is free. Verify the current plan before adding one.
- Video inference is external; no GPU generation on the Render API.
- If a provider cannot be integrated without a paid hosting/queue component, defer that part rather than silently increasing cost.

## Storage and privacy

Never persist user accounts/profiles, prompts, scripts, storyboards, uploaded source media, generated images/audio/videos or permanent project records.

Allowed only during active processing:
- Minimal job status/progress with a short TTL.
- Temporary source, intermediate and output files.
- Short-lived download token/metadata.

Delete on successful download, failure, cancellation, timeout and restart recovery. Use orphan cleanup as a second line of defence. Never log raw prompts, uploaded data, generated media, signed URLs or secrets.

Narova controls its own cleanup only. External model providers may retain submitted prompts/media under their own policies; verify and disclose those terms rather than promising provider-side deletion.

## Database decision

A permanent PostgreSQL database is not needed for this MVP. The earlier Neon project should remain unused for user content and generation records. Do not add SQLAlchemy models, Alembic migrations, user/project CRUD or persistent history without a newly approved requirement.

## Security and reliability

- Keep API keys server-side.
- Apply request, file-size, duration, concurrency and rate limits.
- Validate provider output URLs and download sizes.
- Use timeouts and bounded retries.
- Treat provider responses as untrusted input.
- Make cleanup idempotent and test every success/failure path.
