# Changelog

## 2027-01-01
- Added a server-side Agnes video adapter for the documented agnes-video-v2.0 asynchronous API.
- Added a strict zero-cost gate: provider disabled by default, explicit free-access confirmation required, only the allowlisted free model accepted, unknown hosts and missing keys rejected.
- Added a provider status endpoint that never returns API credentials.
- Added frame-count validation for the provider's 8n+1 and 441-frame constraints; one request cannot cover the full 30-second target.
- Added tests for disabled-by-default behavior, paid model blocking, missing credentials, host validation and frame limits.
- Real generation remains disabled pending verification of the user's actual Agnes account quota and billing behavior.

## Earlier foundation
- React + TypeScript + Vite frontend on GitHub Pages.
- FastAPI backend on Render with health checks and CI.
- Zero-permanent-storage product contract.
- 30-second target, maximum free quality and $0.00 budget.
