# Narova Improvement Backlog

## P0 — $0 MVP

- [x] Lock 30-second output and $0.00 generation budget.
- [x] Add Agnes Video 2.5 Flash adapter scaffold.
- [x] Block paid/unknown model IDs and unverified provider configuration.
- [x] Add provider status endpoint without exposing credentials.
- [x] Add tests for cost gates and clip duration constraints.
- [x] Verify latest Render deployment is live and health checks return HTTP 200.
- [x] Disable Agnes generation until account-level $0 entitlement is verified.
- [ ] Verify exact Agnes Flash model pricing, entitlement and remaining quota in the account console without submitting a generation request.
- [ ] Confirm the free LLM model and account-level zero-cost entitlement.
- [ ] Implement ephemeral job state, progress, expiry and cancellation.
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
- Render deployment commit: `83c372c` (confirmed live before the latest safety-flag deploy).
- Agnes generation gate: false pending account verification.
