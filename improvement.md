# Narova Improvement Backlog

## P0 — $0 MVP

- [x] Lock 30-second output and $0.00 generation budget.
- [x] Add Agnes Video 2.5 Flash adapter scaffold.
- [x] Block paid/unknown model IDs and unverified provider configuration.
- [x] Verify Render API deployment and health checks.
- [x] Disable Agnes generation until account-level $0 entitlement is verified.
- [x] Add provider and clip-duration tests.
- [x] Add process-local ephemeral job store with prompt validation, lifecycle transitions, cancellation, prompt clearing and TTL cleanup tests.
- [x] Add job create/status/cancel API contract and safe public response schemas.
- [x] Make job creation fail closed with HTTP 503 until a real executor is ready; no fake queued jobs or provider calls.
- [x] Add secure temporary workspace foundation with private permissions, path validation, symlink checks, size accounting and deterministic cleanup tests.
- [x] Add startup orphan-workspace cleanup for the single-worker process-local deployment.
- [x] Verify backend CI: Ruff and pytest passed (72 tests), including workspace, storyboard and media safety tests.
- [x] Implement bounded FFmpeg/ffprobe assembly for 30-second H.264 MP4 output in landscape, portrait and square aspect ratios; cap encoder to one thread for the free instance.
- [x] Add bounded provider polling and sequential three-scene orchestration behind the zero-cost gate.
- [x] Add HTTPS-only, public-address-checked clip downloader with no redirects and strict byte/content-type limits.
- [x] Connect scene generation, downloading and MP4 assembly into a single pipeline with failure/cancellation workspace cleanup.
- [x] Add five-minute ephemeral artifact storage, download route, periodic expiry sweep and shutdown cleanup.
- [x] Add deterministic three-scene storyboard planning without paid LLM calls.
- [x] Expose FFmpeg and ffprobe availability in the API readiness response.
- [x] Confirm FFmpeg and ffprobe are included in Render's native runtime.
- [x] Wire the media pipeline and artifact publishing into a bounded in-process job executor (one active, one queued job).
- [x] Connect executor progress, cancellation, timeout and cleanup; add startup orphan cleanup for process restarts.
- [ ] Verify exact Agnes Flash model pricing, entitlement and remaining quota in the account console without submitting a generation request.
- [x] Remove LLM spend from the initial storyboard path with deterministic local planning; optional LLM enhancement remains deferred.
- [x] Implement sequential three-scene orchestration; keep actual provider calls disabled until account-level $0 entitlement is verified.
- [x] Implement FFmpeg MP4 assembly.
- [x] Implement expiring MP4 download delivery; connect artifact publishing to the executor.
- [x] Verify `/ready` reports FFmpeg and ffprobe available in the deployed service via Render smoke workflow.
- [ ] Connect frontend prompt/progress/download flow to the API only after real job execution is ready.
- [ ] Test end-to-end deletion across every executor exit path, including process restart.
- [ ] Run a real short video API test only after explicit $0 account verification.

## Product invariants

- Maximum available quality from verified free access.
- Exactly $0.00 AI budget; unknown or paid pricing fails closed.
- No paid fallback, automatic credit purchase or paid retry.
- No permanent user media, prompts, history or project library.
- Generate → deliver → delete.
- Do not misrepresent still images as generated video.

## Current deployment

- Frontend: https://mati-tech.github.io/narova/
- Backend: https://narova-api.onrender.com
- Agnes generation gate: false pending account verification.
- Job store: process-local and ephemeral.
- Job API contract: implemented; job creation disabled until execution is complete.


## Provider research — 2027-01-01

The $0 target remains a hard requirement. Do not select a provider merely because sign-up is free or because the account has no prepaid balance.

- **Agnes Video 2.5 Flash:** official pricing lists $0/second for eligible default-user trial access, while Agent Plan usage is charged at list price and excluded from limited-time free offers. The configured key returned HTTP 401 on the controlled integration attempt. Keep the provider gate OFF until the key authenticates and the account console confirms default-user trial eligibility. References: [Agnes pricing](https://wiki.agnes-ai.com/en/docs/pricing), [Agnes FAQs](https://wiki.agnes-ai.com/en/docs/faqs).
- **CLōD:** advertises 3 free video requests per user per day and says free requests are never charged; it also publishes per-model video prices and says to check model eligibility / estimate before generation. Generated media is retained until deleted or until a shorter project retention period. Do not integrate until a no-charge estimate is proven for the selected model and an acceptable deletion/retention mechanism is verified. References: [CLōD pricing](https://clod.io/pricing), [Unified API](https://clod.io/unified-ai-api), [Video API pricing](https://clod.io/video-api-pricing).
- **Vaideo:** advertises 5 free API credits for new accounts and 30-second free browser videos, but its API documents account-level video records and signed downloads without a documented delete endpoint. It also produces narrated/storyboard-style videos rather than the same direct cinematic clip-generation workflow. Do not switch without verifying privacy, deletion and exact free API allowance. References: [Vaideo API](https://vaideo.org/en/api/), [Vaideo OpenAPI](https://app2.vaideo.org/api/v1/openapi.json).

**Provider acceptance checklist:** exact model and account tier; estimate/preflight returns $0; exhausted free quota returns a hard error rather than paid fallback; no auto-reload or paid credit purchase; bounded request count; and documented cleanup/retention acceptable for Narova. No alternative provider is currently approved for live generation.
