# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 2 — Provider safety and ephemeral generation workflow  
**Overall status:** Frontend and Render API deployed. Agnes adapter is present, but video generation is intentionally locked OFF until the exact Flash model price and account entitlement are verified.

## Locked target

- 30-second final video.
- Maximum quality available from a genuinely free provider.
- Hard AI budget: $0.00 per video.
- No paid fallback, paid retry or automatic credit purchase.
- No permanent accounts, history, libraries or media storage.
- Generate → deliver → delete.

## Completed

- [x] Frontend and FastAPI foundation deployed.
- [x] Agnes Video 2.5 Flash adapter scaffold and API payload/polling path implemented.
- [x] Paid Agnes Video 2.5 model rejected by the adapter allowlist.
- [x] Legacy Agnes Video v2.0 removed from the allowlist.
- [x] Provider disabled by default; explicit free-access gate required.
- [x] Render deployment for commit 83c372c confirmed live.
- [x] Render application logs show repeated successful `GET /health` responses (HTTP 200).
- [x] Agnes free-access confirmation flag set to **false** until account-level zero-price entitlement is verified.
- [x] Unit tests cover provider gates and 4–12 second clip duration constraints.

## Provider verification — BLOCKED

Agnes public documentation confirms the standard `agnes-video-2.5` model has a 720P list price of **$0.025/second**. Do not use that paid model.

Agnes's public model reference identifies `agnes-video-2.5-flash` as a 720P Flash video model and describes a limited-time $0/second promotion, but current public documentation also says free/default video RPM is dynamically determined. Public information does not establish a guaranteed free daily video allowance or prove that this specific API key receives a $0 charge. A missing payment card is not sufficient proof that no credits or other balance can be consumed.

**Safety decision:** `AGNES_FREE_ACCESS_CONFIRMED=false` in Render. No video-generation request has been submitted. Do not enable the flag or run a real generation test until the Agnes console/account explicitly confirms that this exact model and API key are billed at $0, with no paid credits, subscription credits, or fallback billing path involved.

References:
- [Agnes Video 2.5 official API and billing documentation](https://agnes-ai.com/en/docs/agnes-video-25)
- [Agnes public model reference](https://github.com/AgnesAI-Labs/skills/blob/main/agnes-ai-models/references/model_catalog.md)
- [Agnes plan and quota rules](https://agnes-ai.com/zh-Hans/docs/tokenplan)

## Current video adapter

- Candidate model: `agnes-video-2.5-flash`.
- Resolution: 720P only.
- Clip duration: 4–12 whole seconds.
- 30 seconds requires at least three clips (for example 12 + 12 + 6 seconds).
- Submit: `POST /v1/videos`.
- Poll: `GET /agnesapi?video_id=...&model_name=agnes-video-2.5-flash`.
- No paid fallback; no automatic retry after an ambiguous submission.
- Adapter is present but generation is disabled by the runtime safety gate.

## Live services

- Frontend: https://mati-tech.github.io/narova/
- API: https://narova-api.onrender.com
- Provider status: https://narova-api.onrender.com/providers/status

## Remaining — priority order

- [ ] Verify Agnes Flash $0 entitlement and quota in the account console without submitting a generation request.
- [ ] Add/verify a free LLM storyboard adapter only after account-level pricing is confirmed.
- [ ] Implement ephemeral job state, progress, expiry and cancellation without a permanent database.
- [ ] Implement safe polling, bounded timeouts and quota-aware serialized clip generation.
- [ ] Add FFmpeg assembly and expiring MP4 delivery.
- [ ] Connect the frontend prompt form to the job API.
- [ ] Verify cleanup on success, failure, timeout, cancellation and restart.
- [ ] Run a short video test only after the $0 account entitlement is explicitly confirmed.

## Privacy

Temporary files and short-lived job state only. Never log prompts, media, signed URLs or credentials. Narova cleanup cannot guarantee deletion from third-party provider systems; provider retention must be reviewed and disclosed separately.
