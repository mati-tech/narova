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

## Product decision: generate, deliver, delete

- [x] User confirmed that Narova should return the finished video and retain nothing permanently.
- [x] User selected 30 seconds, maximum available quality and a strict $0 generation budget.
- [ ] Implement automatic deletion for every temporary input, intermediate and output.
- [ ] Add expiring job status/download tokens and cleanup for failed, abandoned and completed jobs.
- [ ] Disclose third-party AI provider processing and retention.

## Provider decision

- **Primary candidate to validate:** Agnes AI free/default video access, specifically a video model and API route that is confirmed to return outputs without paid credits or a paid subscription.
- **Important:** Agnes Video 2.5 has published paid API pricing and is not an allowed default under the $0 rule. Never call it unless a future user explicitly changes the budget.
- **Fallback for manual quality testing:** Google Flow's consumer interface has daily free credits, but it is not a backend API entitlement and must not be automated or scraped as Narova's provider.
- **Open-weight fallback:** Wan models are free to download under their model licenses, but inference needs a GPU. Use only a genuinely free hosted GPU runtime if available; do not assume one.
- **LLM:** use an available free text-model tier for script/scene planning. Keep this independent from video generation.
- **No paid fallback:** if free video quota is exhausted, show a clear unavailable/try-later message. Never silently route to a paid model.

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
- Use worker-local temporary files only where the platform supports the required runtime; otherwise use provider output temporarily and stream it to the browser with immediate cleanup.
- If the free provider's API, quota or terms cannot be verified, do not integrate it as an assumed-free dependency.

## Cost safeguards (hard requirements)

- Default and maximum generation budget: exactly $0.
- Disable paid providers and paid model IDs in configuration.
- No auto top-up, credit purchase, paid fallback or retry that can incur charges.
- Check free quota/eligibility before starting a job when the provider exposes that information.
- Cap total scene count, duration and retries; a 30-second output may be assembled from several short generated clips only if every clip is covered by free quota.
- Reject any job if its expected provider charge is non-zero or cannot be established as zero.
- Track only transient cost/usage totals during the job; never retain user content.

## Privacy and deletion requirements

- Do not persist prompts, uploaded source files, generated scenes, audio, video, user profiles or generation history.
- Keep only minimum job metadata while a generation is in progress.
- Apply a short TTL to job state and download access.
- Delete temporary files after successful delivery, on failure/cancellation, and through orphan cleanup.
- Do not claim third-party providers delete data unless their terms/API settings confirm it. Explain provider-side processing and retention.
- Redact prompts, file contents, signed URLs and credentials from logs.

## Remaining work
- [ ] Validate an actually free Agnes video API model, endpoint, account quota, commercial terms, watermarking and data-retention policy.
- [ ] Build an Agnes video provider adapter with paid model IDs explicitly blocked.
- [ ] Build a free LLM adapter for script and scene planning.
- [ ] Implement a temporary job lifecycle, progress and quota-aware admission.
- [ ] Add 30-second scene planning and FFmpeg assembly.
- [ ] Add expiring download delivery and deterministic deletion tests.
- [ ] Test quality with fixed prompts; publish limitations honestly.
- [ ] Add rate limits and abuse protection without introducing paid dependencies.

## Next milestone
Verify the free provider account and API entitlement first. Then implement a single end-to-end test: prompt → free LLM scene plan → free video clips → 30-second FFmpeg MP4 → temporary download → verified deletion. Do not incur charges at any point.

## Separate projects
Narova is text/story-to-video. It is not the offline PC application for extracting viral short clips from long videos, and it is not Nova Market.
