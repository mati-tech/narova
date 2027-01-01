# Narova Architecture

```mermaid
flowchart TD
  U[Creator] --> FE[React + Vite on GitHub Pages]
  FE --> API[FastAPI on Render]
  API --> AUTH[Authentication and authorization layer]
  API --> DB[(Neon PostgreSQL)]
  API --> Q[Background job queue]
  Q --> WORKER[Render background worker]
  WORKER --> LLM[LLM provider]
  WORKER --> IMG[Image provider]
  WORKER --> TTS[Text-to-speech provider]
  WORKER --> VID[Optional video provider]
  WORKER --> FF[FFmpeg renderer]
  API --> STORE[Object storage adapter]
  FF --> STORE
  WORKER --> DB
```

## Responsibilities
- Browser: prompt entry, storyboard editing, project management, progress and playback.
- API: authentication, authorization, validation, project CRUD, job creation and signed asset access.
- Database: Neon PostgreSQL stores durable project, scene, asset, job and usage metadata.
- Worker: provider orchestration and media rendering.
- Storage: selected object-storage provider, accessed with short-lived signed URLs.

## Deployment boundaries
GitHub Pages serves static assets only; it cannot host Python or secrets. Render hosts the FastAPI API and a separate worker for long-running jobs. Neon provides managed PostgreSQL. Media object storage is a separate provider decision and remains behind an adapter. GPU-intensive models belong on a dedicated GPU runtime/provider.

## Database connection policy
- Use Neon's pooled connection string for normal API traffic.
- Use Neon's direct/unpooled connection string for Alembic migrations and other session-dependent administrative tasks.
- Keep both connection strings in Render secrets/environment configuration only. Never put them in Vite variables or browser bundles.
- Use SQLAlchemy 2 and Alembic; test migrations against a disposable development branch/database before production changes.

## Job states
queued -> running -> succeeded | failed | cancelled

Progress must be monotonic. Retries must be bounded and safe. A worker restart must not silently mark a job successful.

## Provider interfaces
Define independent protocols for script generation, image generation, TTS, optional image/video generation and media storage. Each adapter reports provider/model identity and normalized errors. Deterministic fake providers must support tests.
