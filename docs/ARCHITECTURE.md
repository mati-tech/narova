# Narova Architecture

## Product contract

Narova generates a video, delivers it to the user, and deletes all Narova-controlled temporary content. It is not a video-hosting platform. No permanent user account, prompt history, project library, media archive or generation history is required for the MVP.

```mermaid
flowchart TD
  U[User] --> FE[React frontend on GitHub Pages]
  FE --> API[FastAPI on Render]
  API --> Q[Short-lived job queue and status TTL]
  Q --> W[Render background worker]
  W --> LLM[LLM: prompt and scene planner]
  W --> VID[Text/image-to-video provider]
  W --> TTS[Optional voice/audio provider]
  W --> FF[FFmpeg assembly]
  FF --> TMP[Temporary output]
  TMP --> D[Expiring download endpoint]
  D --> U
  W --> CLEAN[Cleanup and TTL enforcement]
  CLEAN --> TMP
  CLEAN --> Q
```

## Components

- **Browser:** prompt input, generation progress and final download. It does not receive provider API keys.
- **API:** validates requests, creates a short-lived job token, enqueues work, exposes job status and download access.
- **Queue/job state:** stores only the minimum transient state needed to coordinate an active job. Apply TTLs and do not store prompt text longer than processing requires.
- **Worker:** orchestrates LLM planning, video generation, optional voice/audio and FFmpeg.
- **AI adapters:** separate interfaces for LLM, video, image and TTS providers. Normalize errors, timeouts, usage and costs.
- **Temporary workspace:** worker-local disk/RAM for in-flight files. Never treat Render's ephemeral filesystem as permanent storage.
- **Delivery:** stream the output or use temporary object storage only when necessary. Use an unguessable, expiring download token.

## Storage policy

### Never persist as product data
- User accounts or profiles.
- Prompts, scripts, storyboards or generation history.
- Uploaded source media.
- Generated images, audio or videos.
- Permanent project or asset records.

### Allowed only during active processing
- Minimal job status and progress with a short TTL.
- Temporary source, intermediate and output files.
- Short-lived download token/metadata.
- Operational metrics that do not contain prompts or media.

Prefer worker-local temporary files and stream the completed file through the API. If temporary object storage is needed for large outputs or decoupled delivery, enforce a short lifecycle expiry and explicit deletion after download. A periodic cleanup task must remove orphaned files. TTL expiry is a backup, not the only cleanup mechanism.

## Job lifecycle

`queued → running → ready → downloaded → deleted`

Failure paths:

`queued/running → failed/cancelled/expired → deleted`

Requirements:
- Bounded generation time, retries and maximum file sizes.
- Idempotent cleanup that can run more than once.
- Cleanup on success, failure, cancellation and timeout.
- Worker startup/recovery cleanup for abandoned local temp directories.
- TTL on job status and download tokens.
- Do not report a job as delivered until the download response succeeds; retain output only for the configured short download window.
- Never log raw prompts, uploaded data, generated media, signed URLs or secrets.

## Provider architecture

1. **LLM provider:** converts the user's idea into a concise script and scene plan. Use a free-tier model for development, but keep the adapter replaceable.
2. **Video provider:** generates actual moving scenes. This is the main variable cost and quality driver.
3. **Optional TTS/audio provider:** narration, dialogue and sound where the video model does not provide suitable native audio.
4. **FFmpeg:** joins clips, balances audio, adds captions and exports MP4.

A provider's consumer website free plan is not automatically an API entitlement. Verify API access, commercial rights, rate limits, output watermarking and data-retention terms before integration.

## Database decision

A permanent PostgreSQL database is not needed for this MVP. The Neon project was created during an earlier plan but should remain unused for user content and generation records. Do not add SQLAlchemy models, Alembic migrations, user/project CRUD or persistent history unless a concrete requirement is approved later.

## Deployment boundaries

- GitHub Pages serves static frontend assets only.
- Render hosts the API and separate background worker.
- GPU-heavy inference is delegated to an external provider/API; a standard Render instance is not a suitable video-generation GPU.
- Provider secrets remain in Render environment variables.
- If the output is too large to stream from the worker, add a temporary storage adapter with strict expiry rather than a permanent media bucket.

## Privacy caveat

Narova can control its own storage and cleanup. It cannot guarantee that an external model provider immediately deletes submitted prompts or media. Choose providers with suitable API data policies, review their terms, and disclose third-party processing to users.
