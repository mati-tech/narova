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
- [x] Render API deployment and `/health` verification.
- [x] User confirmed no permanent storage/library/history.
- [x] User selected 30 seconds, maximum available free quality and $0 generation budget.
- [ ] Phase 2: temporary job lifecycle, quota guard, progress and cleanup.
- [ ] Phase 3: free LLM prompt-to-script/storyboard adapter.
- [ ] Phase 4: verify and integrate a genuinely free video-generation API.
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

### First video candidate: Agnes AI free/default access

- Verify the exact free model ID, endpoint, account eligibility, rate limits, output quality and data policy.
- Official Agnes documentation publishes paid pricing for Agnes Video 2.5; this model is not allowed in the $0 configuration.
- Some Agnes free/default routes are advertised, but the account's actual entitlement and exact free video model must be verified before implementation.
- A third-party repository claiming unlimited free use is not proof of an unlimited or permanent official API entitlement.
- Implement only an explicit allowlist of models confirmed to cost $0 for the active account.
- If the provider exposes no reliable quota/billing signal, disable automatic production use until verified.

### Google Flow — manual benchmark only

Google Flow offers free daily consumer credits, with model and generation limits. It is useful for comparing visual quality, but it is not a public backend API entitlement. Do not automate the consumer UI or use it as Narova's production API.

### Wan open-weight models — optional experiment

Open weights avoid per-request model API charges, but video inference requires GPU compute. Use only a genuinely free hosted GPU runtime with appropriate usage rights and availability. No paid GPU, Render GPU or assumed-free notebook.

### LLM

Use a free text-model tier for prompt expansion, scripts and scene planning. Keep the LLM adapter separate from the video provider. Free LLM access does not imply free video generation.

## Quality and composition plan

- Aim for a coherent 30-second story assembled from multiple short generated shots.
- Use consistent character/subject descriptions, style, lighting and shot continuity instructions in the scene plan.
- Generate at the highest resolution supported by the free entitlement, not an unsupported premium setting.
- Use FFmpeg for clip timing, transitions, audio normalization, optional narration and captions.
- Run a fixed evaluation set: cinematic landscape, product advert, human subject, nature/action, animated scene.
- Score prompt adherence, motion coherence, identity consistency, artifacts, resolution, audio and render success.
- Never disguise still-image pans or slideshows as real text-to-video output.

## Zero-cost controls

- Hard ceiling: $0.00.
- Allowlist only verified free provider/model/route combinations.
- Reject unknown or paid model IDs and any request with non-zero or uncertain price.
- No card-backed auto top-up, credit purchase or paid fallback.
- Cap duration at 30 seconds, scene count, concurrency, input size, retries and generation time.
- Do not retry failed/poor scenes automatically without checking that the provider call remains free.
- On quota exhaustion, show a wait/retry-later message.
- Expose no paid model selection in the user interface.
- Test cost-guard behavior with mocked provider prices: zero accepted; positive/unknown rejected.

## Hosting and storage

- Frontend: React + TypeScript + Vite on GitHub Pages.
- API: existing FastAPI Render free web service, subject to sleep/resource limits.
- Long-running worker/queue: do not assume Render worker or queue infrastructure is free. Build a prototype within verified free limits; revisit only if a free execution path is available.
- FFmpeg: use only where CPU/time limits are sufficient.
- No permanent database or media storage; Neon is provisioned but unused.
- Temporary local files or temporary transfer only, followed by deterministic deletion.

## Phases

- **Phase 0 — Product definition:** completed.
- **Phase 1 — Cloud foundation:** completed (frontend Pages and Render API health verified).
- **Phase 2 — Ephemeral job system:** transient job token/status, quota guard, temporary files, TTL and cleanup.
- **Phase 3 — Free LLM planning:** prompt normalization, script, storyboard and scene prompts.
- **Phase 4 — Free video provider:** validate free API access, integrate provider adapter and quality tests.
- **Phase 5 — Final delivery:** FFmpeg 30-second MP4, expiring download and deletion tests.
- **Phase 6 — Launch readiness:** rate limiting, abuse prevention, privacy disclosures, quota monitoring and operational hardening.

A phase is complete only after implementation, tests, documentation and verification. Keep Narova separate from the offline long-video clipping project and Nova Market.
