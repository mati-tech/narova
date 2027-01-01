# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 2 — Provider safety and ephemeral generation workflow  
**Overall status:** Frontend and Render API deployed. Agnes video generation remains locked OFF pending account-level zero-cost verification.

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
- [x] Provider disabled by default; explicit free-access gate required.
- [x] Render API deployment verified live with successful health checks.
- [x] Agnes free-access confirmation flag set to **false** until account-level zero-price entitlement is verified.
- [x] Provider tests cover model gates and 4–12 second clip duration constraints.
- [x] Added a process-local, thread-safe ephemeral job store with prompt validation, lifecycle transitions, cancellation, terminal prompt clearing and TTL cleanup.
- [x] Added deterministic tests for job expiry, cleanup, invalid transitions and prompt removal.
- [x] Added a public job-status serializer that omits the private prompt; regression test passes.
- [x] Latest backend CI run passed: Ruff and pytest.

## Provider verification — BLOCKED

Agnes public documentation confirms the standard `agnes-video-2.5` model has a 720P list price of **$0.025/second**. Do not use that paid model.

Agnes's public model reference describes `agnes-video-2.5-flash` as a limited-time $0/second promotion, but this does not prove that the configured API key has that entitlement or a guaranteed free quota. A missing payment card is not sufficient proof that no credits or other balance can be consumed.

**Safety decision:** `AGNES_FREE_ACCESS_CONFIRMED=false` in Render. No video-generation request has been submitted. Do not enable the flag or run a real generation test until the Agnes console/account explicitly confirms that this exact model and API key are billed at $0, with no paid credits, subscription credits, or fallback billing path involved.

References:
- [Agnes Video 2.5 official API and billing documentation](https://agnes-ai.com/en/docs/agnes-video-25)
- [Agnes public model reference](https://github.com/AgnesAI-Labs/skills/blob/main/agnes-ai-models/references/model_catalog.md)
- [Agnes plan and quota rules](https://agnes-ai.com/zh-Hans/docs/tokenplan)

## Current video adapter

- Candidate model: `agnes-video-2.5-flash`.
- Resolution: 720P; clip duration: 4–12 whole seconds.
- 30 seconds requires at least three clips (for example 12 + 12 + 6 seconds).
- Submit: `POST /v1/videos`; poll: `GET /agnesapi?video_id=...&model_name=agnes-video-2.5-flash`.
- No paid fallback; no automatic retry after an ambiguous submission.
- Adapter is present but generation is disabled by the runtime safety gate.

## Ephemeral job store

- Process-local memory only; no database or permanent job history.
- 20-minute default TTL; expired jobs are removed on lookup or explicit cleanup.
- Prompt is held only while a job is active and cleared on completion, failure or cancellation.
- Only lifecycle metadata is intended for public status responses; prompt must never be returned or logged.
- This is the storage foundation, not yet an end-to-end job API or generation worker.
- Latest source commit: `45e1991` (job store import fix); latest CI run passed.

## Live services

- Frontend: https://mati-tech.github.io/narova/
- API: https://narova-api.onrender.com
- Provider status: https://narova-api.onrender.com/providers/status

## Remaining — priority order

- [ ] Add job create/status/cancel API routes and safe public response schemas.
- [ ] Add a bounded background execution path compatible with free hosting limits; account for Render restarts and single-process in-memory state.
- [ ] Verify Agnes Flash $0 entitlement and quota in the account console without submitting a generation request.
- [ ] Add/verify a free LLM storyboard adapter only after account-level pricing is confirmed.
- [ ] Implement quota-safe multi-clip generation, only after video billing is verified.
- [ ] Add FFmpeg assembly and expiring MP4 delivery.
- [ ] Connect the frontend prompt form to the job API.
- [ ] Verify cleanup on success, failure, timeout, cancellation and restart.
- [ ] Run a short video test only after the $0 account entitlement is explicitly confirmed.

## Privacy

Temporary files and short-lived job state only. Never log prompts, media, signed URLs or credentials. Process-local state is lost on restart; jobs must fail safely rather than imply durable execution. Narova cleanup cannot guarantee deletion from third-party provider systems; provider retention must be reviewed and disclosed separately.
