# Changelog

## 2027-01-01
- Locked Narova's generation target to 30 seconds, maximum quality available from a verified free model, and a hard $0.00 generation budget.
- Prohibited paid fallback, auto top-up, credit purchases and any API route with unknown/non-zero pricing.
- Selected Agnes AI free/default video access as the first candidate to validate; Agnes Video 2.5 is explicitly excluded because its published API pricing is paid.
- Added Google Flow as a manual free-credit quality benchmark only, not a backend API integration.
- Documented Wan open-weight models as an optional GPU experiment only when a genuinely free GPU runtime is available.
- Added quota-aware admission, scene/retry caps, cost-guard tests and graceful wait behavior when free quota is exhausted.
- Preserved the prompt → generate → download → delete product contract and no-permanent-storage policy.
- Clarified that Render free hosting has limitations and that free background workers/queues must not be assumed.
- Updated the master plan, architecture, project status and README to match the zero-budget target.

## Earlier foundation
- Added React + TypeScript + Vite frontend foundation and responsive landing page.
- Added FastAPI backend with health/readiness endpoints.
- Added backend health tests and GitHub Actions CI.
- Added GitHub Pages deployment workflow and Render API Blueprint.
- Provisioned a dedicated Neon PostgreSQL project; the persistent database is not required by the no-persistence MVP.
- Verified GitHub Pages deployment and Render API `/health` response.
