# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 2 — Current free video provider adapter  
**Overall status:** Frontend and Render API live; Agnes Video 2.5 Flash adapter updated, but generation remains disabled pending deployment and a controlled free-promotion test.

## Locked target

- 30-second final video.
- Maximum quality available from a genuinely free provider.
- Hard AI budget: $0.00 per video.
- No paid fallback, paid retry or automatic credit purchase.
- No permanent accounts, history, libraries or media storage.
- Generate → deliver → delete.

## Completed

- [x] Frontend and FastAPI foundation deployed.
- [x] Server-side Agnes adapter updated to current agnes-video-2.5-flash API shape.
- [x] Paid Agnes Video 2.5 model rejected.
- [x] Retired agnes-video-v2.0 removed from the allowlist.
- [x] Provider disabled by default; explicit free-promotion confirmation required.
- [x] Safe provider-status endpoint; no credentials exposed.
- [x] Unit tests cover provider gates and 4–12 second clip duration constraints.

## Provider integration status

Agnes currently documents Agnes Video 2.5 Flash as a 720P model with a limited-time $0/second promotion. Its list price is $0.025/second, so the promotion must be treated as temporary and must not be assumed permanent. The paid non-Flash Video 2.5 model is excluded.

Flash accepts 4–12 second clips. A 30-second final video therefore requires at least three generation requests (for example 12 + 12 + 6 seconds), followed by local assembly. Free/default video API capacity is limited, so throughput and queue availability are not guaranteed.

The API adapter uses POST /v1/videos with the current Flash payload and polls /agnesapi using both video_id and model_name. No paid fallback or automatic retry of an ambiguous submission is allowed.

## Live services

- Frontend: https://mati-tech.github.io/narova/
- API: https://narova-api.onrender.com
- Provider status: https://narova-api.onrender.com/providers/status

## Remaining

- [ ] Deploy the current Flash adapter and confirm Render is live.
- [ ] Enable the Flash free-promotion gate only for the confirmed $0 model.
- [ ] Run one short test clip and inspect Agnes Usage/Billing afterward.
- [ ] Add robust provider response handling and safe polling.
- [ ] Implement free LLM storyboard adapter.
- [ ] Implement quota-safe multi-clip 30-second generation with serialized submissions.
- [ ] Add temporary job state, progress, expiry and cancellation.
- [ ] Add FFmpeg assembly and expiring MP4 delivery.
- [ ] Connect the frontend prompt form to the job API.
- [ ] Verify cleanup on success, failure, timeout, cancellation and restart.

## Privacy

Temporary files and short-lived job state only. Never log prompts, media, signed URLs or credentials. Narova cleanup cannot guarantee deletion from third-party provider systems; provider retention must be reviewed and disclosed.
