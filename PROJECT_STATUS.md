# Project Status

**Last updated:** 2027-01-01  
**Current phase:** Phase 1 — App skeleton and CI verification  
**Overall status:** Foundation deployed; Phase 2 preparation pending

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

## Live frontend
- **GitHub Pages:** https://mati-tech.github.io/narova/
- The current prompt form is a visual frontend placeholder; it does not yet create projects or call AI services.

## Verification
- GitHub Pages workflow run #53107686047 completed with conclusion **success**, including the build and deploy jobs.
- Backend CI passed on commit `63e12ab`.
- A Render API deployment has not yet been verified.
- No Narova-specific Supabase project has been created or configured.

## Not yet done
- [ ] Commit a frontend package lockfile and switch CI from `npm install` to `npm ci`.
- [ ] Create a dedicated Supabase project for Narova; do not reuse the separate Nova Market project.
- [ ] Configure Supabase Auth, database schema, row-level security and storage.
- [ ] Deploy the API to Render and verify its health endpoint.
- [ ] Configure frontend and backend environment variables without exposing server secrets.
- [ ] Implement authentication and owner-scoped project CRUD.
- [ ] Implement script/storyboard generation and the provider abstraction.
- [ ] Add background jobs, media storage and FFmpeg rendering.

## Next milestone
Start Phase 2 after the dedicated Supabase project is approved and created. Build the authentication and project-persistence foundation with migrations, RLS policies and ownership tests. In parallel, prepare the frontend lockfile and verify the Render API deployment.

## Current blockers / decisions
- A dedicated Supabase project named `narova` in `eu-central-1` was proposed. Creation is awaiting the user's confirmation.
- Keep this project separate from the offline video-clipping application and from the Nova Market ecommerce project.
