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
  JOB --> LLM[Free LLM: script and scene plan]
  LLM --> VID[Verified free video API]
  VID --> CLIPS[Temporary generated clips]
  CLIPS --> FF[FFmpeg assembly]
  FF --> TMP[Temporary 30-second MP4]
  TMP --> D[Expiring download response]
  D --> U
  TMP --> CLEAN[Delete all Narova temporary data]
  CLEAN --> JOB
```

## Components

- **Browser:** prompt input, progress and final download. It never receives provider API keys.
- **API:** validates requests, checks zero-cost eligibility, creates a short-lived job token, coordinates generation and exposes status/download access.
- **Job state:** minimum transient status/progress only, with TTL; no durable user/project records.
- **LLM adapter:** converts the user's idea into a structured scene plan using an available free text-model quota.
- **Video adapter:** generates real moving scenes using only a video model/API confirmed to be free for the configured account.
- **FFmpeg:** joins generated clips, normalizes audio, adds optional captions and exports MP4.
- **Temporary workspace:** per-job temporary files, deleted on all exit paths.
- **Delivery:** stream output or use temporary object storage only if required; use unguessable, expiring access.

## Locked generation profile

- Final output duration: 30 seconds.
- Quality: highest resolution/quality supported by the selected free entitlement.
- Output format: MP4 (H.264/AAC where practical).
- Scene plan: split 30 seconds into provider-supported short shots, then assemble with FFmpeg. Scene lengths must follow the actual free model's supported duration.
- Cost: $0.00 hard ceiling. If any step would charge money, fail closed and ask the user to retry later or use another explicitly free route.
- No automatic paid fallback, credit purchase, auto-reload or paid retry.

## Provider selection

### Video provider — Agnes AI candidate

Agnes is the first provider to validate because its official model catalog advertises free/default access for some model routes. This is not a blanket promise that every video model is free.

- Verify the exact free model ID, API endpoint, account eligibility, quota and response format from official current docs and the user's account dashboard.
- Agnes Video 2.5 is excluded: official API docs publish paid per-second pricing.
- Do not infer free API entitlement from a third-party project README.
- If the only available video API route requires paid points/credits, do not call it.
- Build a provider adapter with an explicit allowlist of verified free model IDs and a test mode that rejects unknown models.

### Manual benchmark — Google Flow

Google Flow's consumer interface advertises daily free credits, but this is not an API entitlement for Narova. Use it only for manual quality comparison. Do not automate browser access, scrape the consumer UI or use personal-account credentials in the backend.

### Open-weight fallback — Wan

Wan model weights may be run without a per-call model API fee, but inference requires GPU compute. Only use if a legitimately free GPU runtime is available and its terms permit the workload. Do not assume Render or a temporary notebook gives free, reliable production inference.

### LLM

Use a free text-model tier for prompt normalization, script and scene planning. LLM and video providers are separate adapters. A free LLM does not make video inference free.

## Zero-cost guard

- Global configured maximum spend is exactly USD 0.00.
- Provider allowlist contains only models verified as free for the active account and API route.
- Reject paid model IDs, paid credit paths, unknown pricing and unverified quota.
- No payment method, auto top-up or paid fallback should be configured.
- Before a job starts, verify the expected charge is exactly zero; if pricing cannot be established, reject.
- Cap output duration at 30 seconds, scene count, concurrency, retries, input size and generation time.
- Do not automatically regenerate low-quality scenes: retries consume quota and can trigger billing on misconfigured providers.
- If quota is exhausted, return a friendly wait/try-later response.
- Record transient usage counts only; delete job usage metadata at expiry.

## Hosting constraints

- GitHub Pages serves the static frontend.
- Existing Render free web service can host a lightweight API, subject to free-plan sleep/resource limitations.
- Do not assume a Render background worker, paid queue or persistent disk is free. Verify the current plan before adding one.
- Video inference is external; no GPU generation on the Render API.
- If a provider cannot be integrated without a paid hosting/queue component, defer that part rather than silently increasing cost.

## Storage and privacy

Never persist as product data:
- User accounts/profiles, prompts, scripts, storyboards or generation history.
- Uploaded source media, generated images, audio or videos.
- Permanent project or asset records.

Allowed only during active processing:
- Minimal job status/progress with a short TTL.
- Temporary source, intermediate and output files.
- Short-lived download token/metadata.

Delete on successful download, failure, cancellation, timeout and worker/API restart recovery. Use orphan cleanup as a second line of defence. Never log raw prompts, uploaded data, generated media, signed URLs or secrets.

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
