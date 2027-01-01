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
- [x] Add secure temporary workspace foundation with path validation, symlink checks, size accounting and deterministic cleanup tests.
- [x] Verify backend CI: Ruff and pytest passed (72 tests), including workspace, storyboard and media safety tests.
- [x] Implement bounded FFmpeg/ffprobe assembly for 30-second H.264 MP4 output in landscape, portrait and square aspect ratios.
- [x] Add deterministic three-scene storyboard planning without paid LLM calls.
- [x] Expose FFmpeg and ffprobe availability in the API readiness response.
- [x] Confirm FFmpeg and ffprobe are included in Render's native runtime.
- [ ] Implement a bounded background execution path compatible with free hosting limits and process restarts.
- [ ] Wire workspace cleanup into every execution exit path and verify orphan cleanup after process restarts.
- [ ] Verify exact Agnes Flash model pricing, entitlement and remaining quota in the account console without submitting a generation request.
- [x] Remove LLM spend from the initial storyboard path with deterministic local planning; optional LLM enhancement remains deferred.
- [ ] Implement quota-safe multi-clip generation for 30 seconds, only after video billing is verified.
- [x] Implement FFmpeg MP4 assembly.
- [ ] Connect assembly to the real executor and provide expiring download.
- [ ] Verify `/ready` reports FFmpeg and ffprobe available in the deployed service.
- [ ] Connect frontend prompt/progress/download flow to the API only after real job execution is ready.
- [ ] Test deterministic deletion across every exit path.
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
