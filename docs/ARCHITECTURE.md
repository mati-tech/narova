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
- Cost: $0.00 hard ceiling. If any step would charge money, fail closed.
- No automatic paid fallback, credit purchase, auto-reload or paid retry.

## Provider selection

### First video candidate: Agnes AI
The official Agnes model catalog documents:
- Video model ID: `agnes-video-v2.0`.
- API: `POST https://apihub.agnes-ai.com/v1/videos`, followed by asynchronous polling using the returned `video_id`.
- Free/default tier: 1 actual video request per minute in its published access table.
- Subscription quotas list 500 video seconds/day for Starter/Plus/Pro; do not mistake these subscription quotas for a guaranteed free/default daily allowance.

Implementation gate:
1. Create/verify an API key on the free/default tier with no paid subscription or top-up.
2. Confirm current model entitlement, points/billing behavior, quota and data terms in the account console.
3. Run one short test and verify no paid balance/credits are consumed.
4. Only then enable `agnes-video-v2.0` in the provider allowlist.

Agnes Video 2.5 is excluded because its official API documentation publishes paid per-second pricing. Do not infer free access to every Agnes video model from the general free API offer or a third-party project README.

### LLM candidate
Use `agnes-2.0-flash` for script and structured scene planning if the active free/default account confirms free text access. The official model catalog documents the chat-completions API. Keep the LLM adapter separate from the video adapter.

### Optional image model
Use `agnes-image-2.1-flash` only if free access is confirmed and reference images improve character/scene consistency. Otherwise omit image generation to preserve the zero-cost ceiling.

### Google Flow — manual benchmark only
Google Flow's consumer interface offers daily credits to non-subscribers, but it is not a backend API entitlement. Use it for manual quality comparison only. Do not automate its consumer UI or scrape it as a Narova provider.

### Wan open-weight fallback
Wan model weights can be run without a per-call model API fee, but inference requires GPU compute. Only use if a genuinely free hosted GPU runtime is available and the license/terms permit the intended use. Do not assume Render or a temporary notebook gives free, reliable production inference.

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
