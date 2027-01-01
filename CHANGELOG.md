# Changelog

## 2027-01-01
- Confirmed the product contract: Narova returns a finished AI-generated video and does not retain user content permanently.
- Reworked the master plan and architecture around prompt → generate → download → delete.
- Removed permanent accounts, user video libraries, prompt history and persistent project/asset records from the MVP scope.
- Defined transient job state, expiring download access, worker-local temporary files and mandatory cleanup paths.
- Clarified that third-party model providers may have their own data-retention policies, which must be reviewed and disclosed.
- Documented free LLM tiers for development separately from paid real video-generation APIs.
- Kept the earlier Render API and GitHub Pages deployment foundation.

## Earlier foundation
- Added React + TypeScript + Vite frontend foundation and responsive landing page.
- Added FastAPI backend with health/readiness endpoints.
- Added backend health tests and GitHub Actions CI.
- Added GitHub Pages deployment workflow and Render API Blueprint.
- Selected Render for API/worker and provisioned a dedicated Neon PostgreSQL project; the persistent database is not needed for the no-persistence MVP.
- Verified GitHub Pages deployment and Render API `/health` response.
