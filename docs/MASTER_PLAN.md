# Narova AI — Master Plan

## Vision

Narova turns a user's idea into a real AI-generated 30-second video. The user submits a prompt, receives a finished MP4, and Narova deletes all Narova-controlled temporary inputs and assets. This is not a video library, editor workspace or long-video clipping application.

## Locked product configuration

| Requirement | Decision |
|---|---|
| Final duration | 30 seconds |
| Quality | Maximum available from verified free model access |
| AI generation budget | **$0.00 per video — hard limit** |
| Paid fallback | Forbidden |
| Automatic credit purchase | Forbidden |
| Permanent media storage | None |
| User history/library | None |
| Delivery | MP4 download, then delete |

The free model may not match the quality of paid premium services. If free quota is unavailable, Narova must wait/fail gracefully rather than charge.

## Non-negotiable requirements

- Prompt → generate → download → delete.
- No permanent accounts, project history, media library or saved prompts in the MVP.
- No permanent storage of uploads, scripts, images, audio or generated videos.
- Temporary processing data is deleted after delivery or on failure, cancellation or expiry.
- Minimal job state and download tokens expire automatically.
- The API must reject any model/route whose cost is non-zero or unknown.
- No paid fallback, billing auto-reload, paid retry or hidden charge.
- External AI provider data retention must be reviewed and disclosed.

## Delivery snapshot

- [x] Phase 0: product direction, architecture and documentation.
- [x] Phase 1 foundation: frontend/backend skeleton, CI and initial tests.
- [x] GitHub Pages frontend deployment verified.
- [x] Render API deployment verified live; `/health` returns HTTP 200 in Render logs.
- [x] Agnes Flash adapter scaffolded and unit-tested.
- [x] Agnes generation gate explicitly disabled pending account-level zero-cost verification.
- [ ] Phase 2: ephemeral job lifecycle, quota guard, progress and cleanup.
- [ ] Phase 3: free LLM prompt-to-script/storyboard adapter.
- [ ] Phase 4: verify and enable a genuinely free video-generation API.
- [ ] Phase 5: FFmpeg 30-second composition, download and deletion verification.
- [ ] Phase 6: cost safeguards, abuse protection and production hardening.

## MVP workflow

1. User enters a text prompt.
2. API validates request and checks the free-provider allowlist/quota.
3. Free LLM creates a structured 30-second scene plan.
4. Free video API generates several short moving clips.
5. Optional free TTS creates narration only if its quota/API is genuinely free.
6. FFmpeg assembles clips, audio and captions into a 30-second MP4.
7. User downloads through a short-lived endpoint.
8. Narova deletes all temporary inputs, clips, audio, output and job state.

## Provider strategy

### Video candidate: Agnes AI Video 2.5 Flash

- Candidate model ID: `agnes-video-2.5-flash`.
- The public Agnes model reference describes Flash as a 720P video model with a limited-time $0/second promotion.
- This promotion is not a guaranteed account entitlement or a permanent free quota. Public free/default video RPM is described as dynamically determined.
- The standard `agnes-video-2.5` model is explicitly priced at $0.025/second for 720P and is forbidden for Narova's $0 budget.
- Runtime gate `AGNES_FREE_ACCESS_CONFIRMED` remains false until the account console verifies this exact API key/model has zero charge and no paid-credit path.
- Do not run generation tests while the entitlement is unverified.
- Flash accepts 4–12 second clips; a 30-second final requires at least three calls, for example 12 + 12 + 6 seconds.
- Keep the adapter provider-agnostic and fail closed on unknown model, price, host or quota state.

References:
- [Agnes Video 2.5 official API/billing page](https://agnes-ai.com/en/docs/agnes-video-25)
- [Agnes public model reference](https://github.com/AgnesAI-Labs/skills/blob/main/agnes-ai-models/references/model_catalog.md)
- [Agnes plan/quota rules](https://agnes-ai.com/zh-Hans/docs/tokenplan)

### LLM candidate

Use a free text model for prompt expansion, scripts and scene planning only after the active account confirms zero-cost entitlement and quota. Keep this adapter independent from video generation. A public free API label alone is not proof that all calls are free.

### Optional image model

Use an image model only if free access is confirmed and reference images materially improve continuity. Otherwise omit image generation to preserve the zero-cost ceiling.

### Google Flow — manual quality benchmark

Google Flow's consumer interface may offer free credits, but that is not a backend API entitlement. Use it for manual quality comparison only; do not automate the UI.

### Open-weight models

Weights can be free, but inference still requires GPU compute. Only use a genuinely free hosted GPU runtime with appropriate usage rights. No paid GPU, Render GPU or assumed-free notebook.

## Quality and composition plan

- Aim for a coherent 30-second story assembled from multiple short generated shots.
- Use consistent subject descriptions, style, lighting and camera language in scene prompts.
- Generate at the highest resolution supported by the verified free entitlement.
- Use FFmpeg for clip timing, transitions, audio normalization and captions.
- Evaluate cinematic landscape, product advert, human subject, nature/action and animation prompts.
- Score prompt adherence, motion coherence, identity consistency, artifacts, resolution, audio and completion time.
- Never disguise still-image pans/slideshows as real text-to-video output.

## Zero-cost controls

- Hard ceiling: $0.00.
- Allowlist only verified free provider/model/route combinations.
- Reject unknown or paid model IDs and any request with non-zero or uncertain price.
- No card-backed auto top-up, credit purchase or paid fallback.
- Cap duration at 30 seconds, scene count, concurrency, input size, retries and generation time.
- Do not retry failed/poor scenes automatically without verifying that the provider call remains free.
- On quota exhaustion, show a wait/retry-later message.
- Expose no paid model selection in the user interface.
- Test cost-guard behavior: zero accepted; positive/unknown rejected.

## Hosting and storage

- Frontend: React + TypeScript + Vite on GitHub Pages.
- API: existing FastAPI Render free web service, subject to sleep/resource limits.
- Long-running worker/queue: do not assume Render worker or queue infrastructure is free. Build within verified free limits; revisit only if a free execution path is available.
- FFmpeg: use only where CPU/time limits are sufficient.
- No persistent database or media bucket; Neon is provisioned but unused.
- Temporary files only, followed by deterministic deletion.

## Phases

- **Phase 0 — Product definition:** completed.
- **Phase 1 — Cloud foundation:** completed (frontend Pages and Render API health verified).
- **Phase 2 — Provider safety and ephemeral job system:** provider gate verified; transient job token/status, quota guard, temporary files, TTL and cleanup remain.
- **Phase 3 — Free LLM planning:** prompt normalization, script, storyboard and scene prompts.
- **Phase 4 — Free video provider:** validate account-level zero-cost access, then integrate/enable provider and quality tests.
- **Phase 5 — Final delivery:** FFmpeg 30-second MP4, expiring download and deletion tests.
- **Phase 6 — Launch readiness:** rate limiting, abuse prevention, privacy disclosures, quota monitoring and operational hardening.

A phase is complete only after implementation, tests, documentation and verification. Keep Narova separate from the offline long-video clipping project and Nova Market.
