# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 2 — Cloud platform setup  
**Overall status:** Frontend and Render API live; Neon project created; database credentials pending

## Completed
- [x] Repository inspected; initially empty.
- [x] Product direction and cloud-first text-to-video scope documented.
- [x] Grouped-commit policy established.
- [x] React + TypeScript + Vite frontend shell and responsive landing page added.
- [x] FastAPI backend with root, health and readiness endpoints added.
- [x] Backend health tests and GitHub Actions CI added.
- [x] Render Blueprint added for the API service.
- [x] Fixed the Vite config TypeScript issue and backend Ruff line-length issue.
- [x] Backend CI passed on commit `63e12ab`.
- [x] Frontend TypeScript check and Vite production build passed.
- [x] GitHub Pages deployment completed successfully on commit `10dad5f` (workflow run [#53107686047](https://github.com/mati-tech/narova/actions/runs/53107686047)).
- [x] Architecture decision: Render for API/worker and Neon for PostgreSQL.
- [x] Dedicated Neon project `narova` created in AWS Frankfurt (PostgreSQL 17); default branch is ready.
- [x] Render free web service `narova-api` created in Frankfurt; first deployment started.

## Live services
- **Frontend:** https://mati-tech.github.io/narova/
- **Backend:** https://narova-api.onrender.com
- **Render dashboard:** https://dashboard.render.com/web/srv-dcrlj7fb9u1s73avh84g

Render deployment completed successfully. Render logs confirm the service started and its `/health` endpoint returned HTTP 200.

The current prompt form is a visual frontend placeholder; it does not yet create projects or call AI services.

## Verification
- GitHub Pages workflow run #53107686047 completed with conclusion **success**, including build and deploy.
- Backend CI passed on commit `63e12ab`.
- Neon project and default branch creation confirmed.
- Render deployment succeeded; initial deploy ID: `dep-dcrlj87b9u1s73avhb5g`. Render logs confirm `GET /health` returned HTTP 200.
- Render service currently has frontend CORS, environment and Python version settings. Database connection secrets have not yet been added.

## Remaining work
- [ ] Add `DATABASE_URL` (pooled) and `DATABASE_URL_UNPOOLED` (direct) to the Render service's Environment page using the Neon dashboard's Connect panel. Keep both values secret.
- [x] Deploy the API to Render and verify `/health` (HTTP 200).
- [ ] Add SQLAlchemy database connection layer and Alembic migrations.
- [ ] Add schema tests and database readiness check.
- [ ] Implement authentication and owner-scoped project CRUD.
- [ ] Commit a frontend package lockfile and switch CI from `npm install` to `npm ci`.
- [ ] Select and configure object storage for generated media.
- [ ] Add background jobs, generation providers and FFmpeg rendering.

## Next milestone
Finish the secure Neon-to-Render connection, verify the live API, then add SQLAlchemy models and Alembic migrations before implementing authenticated project persistence.

## Current decisions and boundaries
- **Frontend:** GitHub Pages.
- **API and worker:** Render; the API service is created, worker will be added when job processing is implemented.
- **Relational database:** dedicated Neon PostgreSQL project in Frankfurt.
- **Runtime DB connection:** pooled URL.
- **Migration DB connection:** direct/unpooled URL.
- **Media storage:** provider decision pending; keep it behind an adapter.
- Authentication implementation will be selected during Phase 2; do not assume Neon Managed Auth is configured.
- Keep Narova separate from the offline video-clipping application and the Nova Market ecommerce project. Do not reuse the Nova Market database.
