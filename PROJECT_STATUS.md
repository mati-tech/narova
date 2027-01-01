# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 1 — App skeleton and CI verification  
**Overall status:** Frontend deployed; cloud backend/database setup pending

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

## Live frontend
- **GitHub Pages:** https://mati-tech.github.io/narova/
- The current prompt form is a visual frontend placeholder; it does not yet create projects or call AI services.

## Verification
- GitHub Pages workflow run #53107686047 completed with conclusion **success**, including the build and deploy jobs.
- Backend CI passed on commit `63e12ab`.
- A Render API deployment has not yet been verified.
- A dedicated Neon project/database has not yet been created or configured.

## Not yet done
- [ ] Commit a frontend package lockfile and switch CI from `npm install` to `npm ci`.
- [ ] Create a dedicated Neon project for Narova and configure its pooled and direct connection strings.
- [ ] Design the PostgreSQL schema and Alembic migrations.
- [ ] Implement authentication and owner-scoped project CRUD.
- [ ] Deploy the API to Render and verify its health endpoint.
- [ ] Configure Render environment variables securely.
- [ ] Select and configure object storage for generated media.
- [ ] Add background jobs, generation providers and FFmpeg rendering.

## Next milestone
Provision a dedicated Neon project for Narova, then implement the database connection layer, schema migrations and owner-scoped project persistence. Deploy the existing FastAPI foundation to Render and verify `/health`.

## Current decisions and boundaries
- **Frontend:** GitHub Pages.
- **API and worker:** Render.
- **Relational database:** Neon PostgreSQL.
- **Media storage:** provider decision pending; keep it behind an adapter.
- Authentication implementation will be selected during Phase 2; do not assume Neon Managed Auth is already configured.
- Keep Narova separate from the offline video-clipping application and the Nova Market ecommerce project. Do not reuse the Nova Market database.
