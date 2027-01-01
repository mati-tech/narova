# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 2 — Provider adapter and zero-cost guard  
**Overall status:** Frontend and Render API live; Agnes adapter scaffolding implemented, real generation disabled pending account verification and API key configuration.

## Locked target
- 30-second final video.
- Maximum quality available from a genuinely free provider.
- Hard AI budget: $0.00 per video.
- No paid fallback, paid retry or automatic credit purchase.
- No permanent accounts, history, libraries or media storage.
- Generate → deliver → delete.

## Completed
- [x] Frontend and FastAPI foundation deployed.
- [x] Server-side Agnes adapter scaffold for agnes-video-v2.0.
- [x] Paid/unknown model IDs rejected.
- [x] Provider disabled by default; explicit free-entitlement confirmation required.
- [x] Safe provider-status endpoint; no credentials exposed.
- [x] Unit tests for provider gates and frame constraints.

## Provider integration status
Agnes documents POST /v1/videos and polling by video_id at /agnesapi. The adapter uses those routes. The model's 8n+1 frame rule and 441-frame ceiling mean one request cannot produce a 30-second clip at 24 fps. Final composition must use multiple clips. Free/default access is documented with a one-request-per-minute limit, but a guaranteed daily free duration quota is not established by the public reference.

Before enabling, verify in the actual Agnes account: model entitlement, zero paid-balance consumption, current quota, commercial-use terms, watermarking and data retention.

## Live services
- Frontend: https://mati-tech.github.io/narova/
- API: https://narova-api.onrender.com
- Provider status: https://narova-api.onrender.com/providers/status

## Remaining
- [ ] Verify actual Agnes account entitlement, quota, billing and terms.
- [ ] Configure API key securely in Render after verification.
- [ ] Run one real short API test and verify no paid balance/credits are consumed.
- [ ] Implement free LLM storyboard adapter.
- [ ] Implement quota-safe multi-clip 30-second generation.
- [ ] Add temporary job state, progress, expiry and cancellation.
- [ ] Add FFmpeg assembly and expiring MP4 delivery.
- [ ] Verify cleanup on success, failure, timeout, cancellation and restart.

## Privacy
Temporary files and short-lived job state only. Never log prompts, media, signed URLs or credentials. Narova cleanup cannot guarantee deletion from third-party provider systems; provider retention must be reviewed and disclosed.
