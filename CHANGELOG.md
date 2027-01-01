# Changelog

## 2027-01-01
- Verified the GitHub Pages deployment for the Narova frontend. Workflow run [#53107686047](https://github.com/mati-tech/narova/actions/runs/53107686047) completed successfully on commit `10dad5f`.
- Selected Render for the FastAPI API and background worker, and Neon for managed PostgreSQL.
- Created a dedicated Neon PostgreSQL 17 project named `narova` in AWS Frankfurt.
- Created and successfully deployed the Render free web service `narova-api` in Frankfurt; Render health-check logs confirmed `/health` returned HTTP 200.
- Added the public API service URL and current cloud provisioning state to project documentation.
- Database connection secrets still need to be added securely in the Render Dashboard.

## Unreleased
- Added React + TypeScript + Vite frontend foundation and responsive landing page.
- Added FastAPI backend with system health and readiness endpoints.
- Added backend health tests and GitHub Actions CI.
- Added GitHub Pages deployment workflow and Render API Blueprint.
- Fixed initial frontend TypeScript and backend Ruff failures.
- Verified backend CI and frontend production build.
- Updated GitHub Pages workflow to request automatic Pages enablement when the site is not configured.
