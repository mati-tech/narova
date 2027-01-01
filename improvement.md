# Narova Improvement Backlog

This backlog tracks the cloud-based text/story-to-video product. It does not include the separate offline long-video clipping application.

## P0 — Zero-budget MVP

### Completed
- [x] React + TypeScript + Vite frontend shell and responsive landing page.
- [x] FastAPI backend with health/readiness endpoints and environment-based CORS.
- [x] Backend lint/test configuration and health tests.
- [x] Backend CI and GitHub Pages deployment foundation.
- [x] Render API deployed and health endpoint verified.
- [x] No-permanent-storage product decision documented.
- [x] Generation target fixed: 30 seconds, maximum available free quality, $0.00 AI budget.
- [x] Paid fallback, paid model IDs and unknown-price routes prohibited in architecture.

### Next — provider validation (do before writing provider integration)
- [ ] Verify Agnes AI free/default account and create API key without paid subscription/top-up.
- [ ] Confirm `agnes-video-v2.0` entitlement, exact request quota, billing/points behavior and output length/resolution.
- [ ] Note that official public catalog lists 1 video request/minute for Free/default; its 500 video seconds/day figure is for subscription tiers, not confirmed Free/default allowance.
- [ ] Confirm commercial-use terms, watermarking, content moderation and provider data-retention policy.
- [ ] Run one short API test and verify no paid balance/credits are consumed.
- [ ] Record verified provider contract and date in docs; do not rely on third-party README claims.
- [ ] If no reliable free video API entitlement exists, stop and present alternatives; do not enable paid billing.

### P1 — Free generation pipeline
- [ ] Implement provider interface and Agnes `agnes-video-v2.0` adapter with strict model allowlist.
- [ ] Add tests proving paid/unknown-price models are rejected before outbound API calls.
- [ ] Implement free LLM adapter (candidate: `agnes-2.0-flash`) for prompt expansion and structured scene plan.
- [ ] Design 30-second scene segmentation based on verified free model clip-length limits.
- [ ] Implement short-lived job state, progress, timeouts and quota-aware admission.
- [ ] Generate real video clips and assemble with FFmpeg.
- [ ] Add free TTS only if its API/terms/limits are verified as $0; otherwise use generated/native audio or no narration.
- [ ] Implement temporary download and deterministic deletion after delivery/failure/expiry.
- [ ] Add tests for success, failure, cancellation, timeout, provider quota exhaustion and restart cleanup.

### P2 — Quality and reliability
- [ ] Evaluate fixed prompts across cinematic, product, human, nature/action and animation scenarios.
- [ ] Measure motion coherence, prompt adherence, consistency, artifacts, resolution, audio and completion time.
- [ ] Add scene continuity prompts and controlled transitions.
- [ ] Cap concurrency, scene count, retries, input size and job duration.
- [ ] Add abuse protection and rate limiting without paid dependencies.
- [ ] Document provider retention and disclose external processing.

### P3 — Future only if budget changes
- [ ] Paid video provider adapters.
- [ ] Paid GPU inference for Wan/open-weight models.
- [ ] Persistent job queue/background worker infrastructure.
- [ ] Higher-volume hosting and commercial launch capacity.

## Product invariants
- 30-second final video.
- Maximum quality available within verified free model access.
- $0.00 generation cost; paid or unknown pricing fails closed.
- No permanent user media, prompt history or project library.
- Generate → deliver → delete.
- Never claim a still-image slideshow is a real generated video.
