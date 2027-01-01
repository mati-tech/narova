# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 5 — Integrated application; first live Agnes request reached provider but returned HTTP 503  
**Overall status:** Frontend and Render API are deployed. User confirmed default-user Agnes access and shared support confirmation of the temporary $0 Flash offer. The new personal key is configured in Render. A controlled 30-second integration job was accepted by Narova, but Agnes returned HTTP 503 on the provider create request; no video was completed. No automatic retry was made. The provider gate has been returned to OFF after the test; no paid fallback is configured.

## Locked target

- 30-second final video.
- Maximum quality available from a genuinely free provider.
- Hard AI budget: $0.00 per video.
- No paid fallback, paid retry or automatic credit purchase.
- No permanent accounts, history, libraries or media storage.
- Generate → deliver → delete.

## Completed

- [x] Frontend and FastAPI foundation deployed.
- [x] Connected the frontend studio to readiness, job creation, progress polling, cancellation and MP4 download APIs.
- [x] Added no-store browser fetches for readiness and job polling, a manual readiness recheck, and no-cache response headers for all API responses.
- [x] Frontend GitHub Pages build and deployment passed on commit `a9ac71f`.
- [x] Latest Render smoke workflow passed: API healthy, FFmpeg/ffprobe present, CORS valid, no-store headers present, `generation_enabled=false` and `provider_enabled=false`; a safe `POST /jobs` probe returned 503 and created no job.
- [x] Agnes Video 2.5 Flash adapter scaffold and API payload/polling path implemented.
- [x] Paid Agnes Video 2.5 model rejected by the adapter allowlist.
- [x] Provider disabled by default; explicit free-access gate required.
- [x] Render API deployment previously verified live with successful health checks; recheck after latest API commits.
- [x] Agnes free-access confirmation flag set to **false** until account-level zero-price entitlement is verified.
- [x] Provider tests cover model gates and 4–12 second clip duration constraints.
- [x] Added a process-local, thread-safe ephemeral job store with prompt validation, lifecycle transitions, progress updates, cancellation, terminal prompt clearing and 30-minute TTL cleanup.
- [x] Added deterministic tests for job expiry, cleanup, invalid transitions and prompt removal.
- [x] Added public job status serialization that omits the private prompt.
- [x] Added FastAPI job API contract: prompt validation, status lookup, cancellation, structured 404/409 responses and safe response schema.
- [x] Job creation fails closed with HTTP 503 while the executor is unavailable; no fake queued jobs or provider requests are created.
- [x] Added secure per-job temporary workspace: restrictive permissions on root and job directories, path traversal protection, symlink checks, size accounting and idempotent cleanup.
- [x] Added startup cleanup of orphaned job workspaces after a process restart (single-worker deployment).
- [x] Latest Backend CI passed Ruff and pytest: **120 tests passed** on the API no-cache change; import ordering is clean.
- [x] Latest frontend Pages deployment passed after readiness/polling cache fixes.
- [x] Added FFmpeg/ffprobe assembly for a 30-second H.264 MP4 with landscape, portrait and square output, stream checks, safe filenames, file-size bounds, one-thread encoding and processing timeout.
- [x] Added a deterministic three-scene storyboard planner (3 × 10 seconds) with continuity instructions and no LLM API cost.
- [x] Added bounded provider polling with exponential backoff; generation-create requests are never automatically retried after ambiguous failures.
- [x] Added sequential three-scene video orchestration behind the provider's zero-cost gate.
- [x] Added bounded provider clip downloads with HTTPS-only URLs, public-address DNS checks, no redirects, content-type validation and byte limits.
- [x] Connected scene generation, clip download and FFmpeg assembly into a single video-file pipeline with failure/cancellation workspace cleanup.
- [x] Added a process-local MP4 artifact registry with five-minute TTL, download cleanup, periodic expiry sweep and shutdown cleanup.
- [x] Added `GET /jobs/{job_id}/download`; completed job status exposes a download URL only when an artifact is available.
- [x] Wired the complete media pipeline into a bounded in-process executor: one active job, one queued job, progress, 25-minute timeout, cancellation and sanitized terminal errors.
- [x] Connected `POST /jobs`, status, cancellation and download routes to the executor/artifact lifecycle; the zero-cost provider gate remains closed.
- [x] Confirmed Render's native runtime includes FFmpeg and ffprobe; no extra package installation is required.

## Provider verification — BLOCKED

Agnes public documentation confirms the standard `agnes-video-2.5` model has a 720P list price of **$0.025/second**. Do not use that paid model.

Agnes Support confirmed in a response shared on 2027-01-01 that `agnes-video-2.5-flash` is currently free for eligible default users under the Angel User Trial Price, for a limited time, subject to dynamic RPM limits. Support also explicitly states that Agent Plan usage is charged at list price using Plan Credits, even when a model has a $0 default-user trial price. User confirmed their account is default/free. Current third-party model tracking also lists Flash 720P as temporarily $0 for default users, but no guaranteed daily quota is published; the provider's 503 response indicates the live generation attempt could not proceed.

**Safety decision:** `AGNES_FREE_ACCESS_CONFIRMED=false` has been restored in Render after one controlled live test. The user confirmed default-user access and supplied Agnes Support's written confirmation of the temporary $0 Flash offer. The new key was used by the backend in one controlled request. Narova accepted the job, but Agnes returned HTTP 503 on the provider create request; the job failed with `provider_temporarily_unavailable`, and no completed clip/video was produced. No create retry was sent because create requests are not safely retryable after ambiguous provider errors. The test gate was closed again immediately after the failure. No paid fallback exists. Check the Agnes console usage/records for the request before any further attempt.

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

## Job API and lifecycle

- `POST /jobs` validates the request but currently returns HTTP 503 `generation_pipeline_unavailable`.
- No job is stored and no provider call is made when the executor is unavailable.
- `GET /jobs/{job_id}` returns only status metadata; prompt text is never serialized.
- `DELETE /jobs/{job_id}` cancels active in-memory jobs and clears the prompt.
- Unknown jobs return 404; terminal jobs cannot be cancelled again (409).
- Process-local memory only; no database or permanent job history.
- 30-minute default TTL; expired jobs are removed on lookup or explicit cleanup.
- Process-local state is lost on Render restart. A production executor must account for restarts and must not imply durable jobs.

## Live services

- Frontend: https://mati-tech.github.io/narova/
- API: https://narova-api.onrender.com
- Provider status: https://narova-api.onrender.com/providers/status

## Remaining — priority order

- [x] Verify backend CI: Ruff and pytest passed (119 tests).
- [x] Render smoke test confirms `/ready` reports FFmpeg and ffprobe installed.
- [x] Render smoke test confirms browser CORS for `https://mati-tech.github.io` and `/providers/status` is reachable.
- [x] Wire the media pipeline into a bounded executor with one active job, one queued job, hard timeout, cancellation and restart cleanup.
- [x] Connect executor progress, cancellation and workspace cleanup to the API's job lifecycle.
- [x] User confirmed their Agnes account is default/free and shared Agnes Support's written explanation of the $0 default-user offer.
- [ ] Verify current quota / RPM in the Agnes console and investigate the HTTP 503 response before another create request.
- [x] Avoid LLM charges in the MVP by adding a deterministic local storyboard planner; optional LLM enhancement remains deferred unless a $0 entitlement is verified.
- [x] Implement sequential multi-clip orchestration and bounded polling; real provider requests remain locked until account-level $0 entitlement is verified.
- [x] Implement the FFmpeg assembly module.
- [x] Implement expiring MP4 artifact storage and download endpoint.
- [x] Connect media generation, artifact publishing and expiring download delivery to the job executor.
- [x] Connect the frontend prompt form to the job API; submission remains disabled unless provider readiness is confirmed.
- [ ] Verify end-to-end cleanup on success, failure, timeout, cancellation and restart once the executor is connected.
- [ ] Run a short video test only after the $0 account entitlement is explicitly confirmed.

## Privacy

Temporary files and short-lived job state only. Never log prompts, media, signed URLs or credentials. Process-local state is lost on restart; jobs must fail safely rather than imply durable execution. Narova cleanup cannot guarantee deletion from third-party provider systems; provider retention must be reviewed and disclosed separately.

## Latest real-provider integration test (2027-01-01)

- [x] Enabled the Agnes Flash provider gate for a controlled integration attempt; no paid fallback is configured.
- [x] Render accepted a real Narova job (`POST /jobs` returned 202).
- [x] The provider returned HTTP 401; Agnes rejected the configured API key before generation. No video was produced.
- [x] Added safe provider error classification and logs without exposing response bodies, prompts or API secrets.
- [x] Frontend now explains provider authentication, insufficient quota, model-not-found, rate-limit and temporary provider errors; Pages build/deploy passed on commit `c049ca1`.
- [ ] Confirm the Agnes account is on default-user trial access (not Agent Plan) and the model/key still show $0/second in the account console.
- [x] User reports replacing the Agnes API key in Render; Render confirms the variable is configured and the environment update deployment is live. The secret value is not exposed to the audit, and authentication remains unverified.
- [ ] After both checks, manually dispatch the live-video workflow with its explicit zero-cost confirmation, then verify output duration and cleanup.


## Latest key configuration check (2027-01-01)

- [x] User reports adding the new personal Agnes API key to Render's `AGNES_API_KEY` environment variable.
- [x] Render's environment-variable listing confirms the variable name is present; secret values remain hidden and were not read or logged.
- [x] Render environment update deployment `dep-dcrofinlk1mc73ap3pag` reached `live`.
- [x] `AGNES_FREE_ACCESS_CONFIRMED` remains false; no generation request was sent and no provider task or charge was initiated during this check.
- [ ] Confirm the Agnes console shows default-user free eligibility and $0 pricing/quota for `agnes-video-2.5-flash` with this key. Agnes documents no separate auth-only check; after $0 eligibility is confirmed, a controlled minimal video request can validate the key.


## Agnes Support clarification (2027-01-01)

- [x] User shared a written Agnes Support response confirming `agnes-video-2.5-flash` is currently $0 for eligible default users under the Angel User Trial Price, for a limited time and subject to dynamic RPM limits.
- [x] Support clarified Agent Plan usage is billed at list price and deducts Plan Credits even for models that are $0 under default-user trial pricing.
- [ ] Verify the actual Narova API account/key is default-user access, not Agent Plan or legacy Token Plan, and that the model pricing console currently displays $0 with free quota available.
- [ ] Only after this account-level check, enable the explicit zero-cost gate and run a controlled end-to-end video test. No paid fallback or automatic retry is allowed.


## First controlled live test with replacement key (2027-01-01)

- [x] User confirmed Agnes account is a default/free user; Agnes Support confirmed `agnes-video-2.5-flash` is temporarily $0 for eligible default users, with dynamic RPM limits.
- [x] Explicitly configured Render provider selection/model/base URL and temporarily enabled the zero-cost gate for one test.
- [x] Render deployment became live; workflow smoke passed and one Narova job was accepted (`POST /jobs` returned 202).
- [x] Agnes create request returned HTTP 503. Narova marked the job `provider_temporarily_unavailable`; no clip or final MP4 was produced.
- [x] No automatic retry was attempted. The zero-cost gate was switched back off immediately after the failed test.
- [x] Restored the GitHub workflow to manual-only live-video execution; no automatic generation on future pushes.
- [ ] Check Agnes account usage/request records to confirm the 503 request incurred no billable usage and to see whether the cause was dynamic RPM or provider availability.
- [ ] Investigate provider 503 response safely, then make one controlled retry only after confirming the prior request was not billed and the provider is available.
