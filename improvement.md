# Narova Improvement Backlog

## P0 — $0 MVP

- [x] Lock 30-second output and $0.00 generation budget.
- [x] Add Agnes Video 2.5 Flash adapter scaffold.
- [x] Block paid/unknown model IDs and unverified provider configuration.
- [x] Verify Render API deployment and health checks.
- [x] Disable Agnes generation until account-level $0 entitlement is verified.
- [x] Add provider and clip-duration tests.
- [x] Add process-local ephemeral job store with prompt validation, lifecycle transitions, cancellation, prompt clearing and TTL cleanup tests.
- [ ] Add job create/status/cancel API routes and safe public response schemas.
- [ ] Implement a bounded background execution path compatible with free hosting limits and process restarts.
- [ ] Verify exact Agnes Flash model pricing, entitlement and remaining quota in the account console without submitting a generation request.
- [ ] Confirm the free LLM model and account-level zero-cost entitlement.
- [ ] Implement quota-safe multi-clip generation for 30 seconds, only after video billing is verified.
- [ ] Assemble MP4 with FFmpeg and provide expiring download.
- [ ] Connect frontend prompt/progress/download flow to the API.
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
- Job store: implemented in source; API routes and worker not yet connected.
