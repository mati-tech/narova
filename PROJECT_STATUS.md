# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 2 — Zero-budget generation architecture  
**Overall status:** Frontend and Render API live; real video generation and temporary delivery are not implemented.

## Locked generation target
- **Finished duration:** 30 seconds.
- **Quality:** Maximum quality available from a genuinely free provider; never claim premium quality if the free model cannot deliver it.
- **AI budget:** $0 per video. No paid fallback, paid retry, credit purchase or automatic billing.
- **Storage:** No permanent user content, library, history or project records.
- **Delivery:** Return the MP4, then delete Narova-controlled temporary files.

## Provider decision
- **First video candidate:** Agnes AI `agnes-video-v2.0`, subject to confirming zero-cost eligibility on the actual API account. The official Agnes model catalog lists a free/default tier with a video rate limit of 1 actual request per minute. Its public quota table does not establish a guaranteed daily free video-seconds allowance for that tier.
- **LLM candidate:** Agnes `agnes-2.0-flash` on free/default access, or another verified free text-model tier.
- **Optional image model:** `agnes-image-2.1-flash` only if the active account confirms zero-cost access and it materially improves continuity.
- **Explicitly excluded:** Agnes Video 2.5; its published API pricing is paid.
- **Manual quality benchmark:** Google Flow has daily consumer credits but is not a Narova backend API entitlement.
- **Open-weight fallback:** Wan models require GPU inference; use only if a genuinely free hosted GPU runtime is available.
- **No paid fallback:** if free quota is exhausted, show a clear unavailable/try-later message.

## Agnes free-tier facts to verify
- Official model catalog lists `agnes-video-v2.0` on `/v1/videos` and 1 actual RPM for Free/default access.
- The same public table lists 500 video seconds/day for Starter/Plus/Pro subscription quotas, not as a guaranteed free/default quota.
- Before implementation, test the free API key and confirm the exact billing/points behavior in the account dashboard. Do not rely on third-party claims of unlimited use.

## Completed
- [x] React + TypeScript + Vite frontend shell and responsive landing page.
- [x] FastAPI backend foundation with root, health and readiness endpoints.
- [x] Backend health tests and GitHub Actions CI.
- [x] GitHub Pages deployment completed successfully.
- [x] Render API deployed; Render logs confirmed `/health` returned HTTP 200.
- [x] Dedicated Neon project was provisioned earlier; it is not required for this no-persistence MVP.

## Live services
- **Frontend:** https://mati-tech.github.io/narova/
- **Backend:** https://narova-api.onrender.com
- **Render dashboard:** https://dashboard.render.com/web/srv-dcrlj7fb9u1s73avh84g

The current prompt form is a frontend placeholder. It does not yet create a generation job or call an AI provider.

## Zero-cost implementation constraints
- GitHub Pages remains the static frontend host.
- Existing Render free web service may host a small API, subject to sleeping/resource limits.
- Render background workers and durable queue infrastructure must not be assumed free. First build a bounded prototype compatible with the existing free service; verify platform limits before production queue design.
- Keep video generation external; do not attempt GPU inference on Render.
- No Neon database, permanent object storage, paid queue, paid GPU or paid AI endpoint for the $0 MVP.
- Use temporary files only where the platform supports the required runtime; stream output and clean up.
- If the provider's API, quota or terms cannot be verified, do not integrate it as an assumed-free dependency.

## Cost safeguards
- Maximum generation budget: exactly USD 0.00.
- Allow only verified free model IDs and account entitlements.
- No auto top-up, credit purchase, paid fallback or retry that can incur charges.
- Check free quota/eligibility before starting where possible.
- A 30-second output may be assembled from several short generated clips only if every clip is covered by free quota.
- Reject jobs if expected charge is non-zero or cannot be established as zero.
- Cap scene count, duration, retries and concurrency.

## Privacy and deletion
- Do not persist prompts, uploads, generated scenes, audio, video, profiles or history.
- Keep minimum job metadata only while a generation is active.
- Apply a short TTL to job state and download access.
- Delete temporary files after successful delivery, on failure/cancellation, and through orphan cleanup.
- Do not claim third-party providers delete data unless their terms/API settings confirm it.
- Redact prompts, file contents, signed URLs and credentials from logs.

## Remaining work
- [ ] Verify Agnes free/default API key, exact zero-cost billing, terms, watermarking and data-retention policy.
- [ ] Run a small `agnes-video-v2.0` API test and confirm no paid balance/credits are consumed.
- [ ] Build an Agnes video adapter with paid model IDs explicitly blocked.
- [ ] Build a free LLM adapter for script and scene planning.
- [ ] Implement temporary job lifecycle, progress and quota-aware admission.
- [ ] Implement 30-second scene planning and FFmpeg assembly.
- [ ] Add expiring download delivery and deterministic deletion tests.
- [ ] Test quality with fixed prompts; publish limitations honestly.
- [ ] Add rate limits and abuse protection without paid dependencies.

## Next milestone
Verify the free provider account and API entitlement first. Then implement: prompt → free LLM scene plan → free video clips → 30-second FFmpeg MP4 → temporary download → verified deletion. Do not incur charges at any point.

## Separate projects
Narova is text/story-to-video. It is not the offline PC application for extracting viral short clips from long videos, and it is not Nova Market.
