# Narova Architecture

```mermaid
flowchart TD
  U[Creator] --> FE[React + Vite on GitHub Pages]
  FE --> API[FastAPI on Render]
  FE --> AUTH[Supabase Auth]
  API --> DB[(Supabase PostgreSQL)]
  API --> STORE[(Supabase Storage)]
  API --> Q[Background job queue]
  Q --> WORKER[Render worker]
  WORKER --> LLM[LLM provider]
  WORKER --> IMG[Image provider]
  WORKER --> TTS[Text-to-speech provider]
  WORKER --> VID[Optional video provider]
  WORKER --> FF[FFmpeg renderer]
  FF --> STORE
  WORKER --> DB
```

## Responsibilities
- Browser: prompt entry, storyboard editing, project management, progress and playback.
- API: authentication, authorization, validation, project CRUD, job creation and signed asset access.
- Database: durable project, scene, asset, job and usage metadata.
- Worker: provider orchestration and media rendering.
- Storage: private media objects accessed with short-lived signed URLs.

## Deployment boundaries
GitHub Pages serves static assets only; it cannot host Python or secrets. Render hosts the API and worker. Supabase provides managed database, authentication and object storage. GPU-intensive models belong on a dedicated GPU runtime/provider.

## Job states
queued -> running -> succeeded | failed | cancelled

Progress must be monotonic. Retries must be bounded and safe. A worker restart must not silently mark a job successful.

## Provider interfaces
Define independent protocols for script generation, image generation, TTS, optional image/video generation and media storage. Each adapter reports provider/model identity and normalized errors. Deterministic fake providers must support tests.
