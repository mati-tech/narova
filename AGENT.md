# Narova — Agent Engineering Instructions

## Mission
Build Narova as a cloud text-to-video service: prompt → generate a 30-second MP4 → deliver → delete all Narova-controlled temporary data.

## Non-negotiable rules
- Maximum quality available from verified free model access.
- Hard AI generation budget: $0.00 per video.
- Never call a paid or unknown-price model.
- No paid fallback, auto top-up or automatic credit purchase.
- No permanent accounts, history, library or media storage in the MVP.
- Do not claim provider-side deletion; review and disclose third-party retention.

## Architecture
- React + TypeScript + Vite frontend on GitHub Pages.
- Python + FastAPI API on the existing Render service.
- No database required for the MVP.
- Agnes agnes-video-v2.0 is the first video candidate, disabled until free entitlement and billing are verified.
- Keep provider keys server-side.
- FFmpeg/ffprobe for final composition.
- Do not assume Render background workers, GPU or persistent disks are free.

## Required workflow
1. Inspect current branch, source files, docs and recent commits before editing.
2. Group implementation, tests, configuration and documentation into meaningful commits.
3. Run relevant lint, tests and builds; report anything not run.
4. Update PROJECT_STATUS.md, improvement.md and CHANGELOG.md with each milestone.
5. Never claim tests, deployments or provider calls succeeded unless verified.

## Security
- Never expose API keys in frontend code or API responses.
- Reject unallowlisted provider/model/host combinations before outbound calls.
- Validate provider IDs, statuses, URLs and downloaded media.
- Bound input size, duration, concurrency, retries and timeouts.
- Redact prompts, media, signed URLs and credentials from logs.
- Make cleanup idempotent and test all success/failure paths.
