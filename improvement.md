# Narova Improvement Backlog

## P0 — $0 MVP
- [x] Lock 30-second output and $0.00 generation budget.
- [x] Add Agnes agnes-video-v2.0 adapter scaffold.
- [x] Block paid/unknown model IDs and unverified provider configuration.
- [x] Add provider status endpoint without exposing credentials.
- [x] Add tests for cost gates and frame constraints.
- [ ] Verify actual Agnes entitlement, quota, billing and terms.
- [ ] Configure Agnes API key securely in Render after verification.
- [ ] Run a real short API test and verify no paid balance is consumed.
- [ ] Implement free LLM storyboard generation.
- [ ] Implement quota-safe multi-clip generation for 30 seconds.
- [ ] Implement temporary job state, progress, expiry and cancellation.
- [ ] Assemble MP4 with FFmpeg and provide expiring download.
- [ ] Test deterministic deletion across every exit path.

## Product invariants
- Maximum available quality from verified free access.
- Exactly $0.00 AI budget; unknown or paid pricing fails closed.
- No paid fallback or automatic credit purchase.
- No permanent user media, prompts, history or project library.
- Generate → deliver → delete.
- Do not misrepresent still images as generated video.
