import asyncio
import shutil
from contextlib import asynccontextmanager, suppress
from typing import Literal

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator
from starlette.background import BackgroundTask

from app.artifacts import ArtifactNotFoundError, EphemeralArtifactStore
from app.executor import JobExecutor, JobQueueFullError
from app.jobs import (
    EphemeralJobStore,
    InvalidJobTransitionError,
    JobNotFoundError,
)
from app.providers.agnes_video import (
    ALLOWED_FREE_VIDEO_MODEL,
    AgnesVideoProvider,
    PaidOrUnknownModelError,
    ProviderDisabledError,
)
from app.settings import settings
from app.workspaces import cleanup_orphan_workspaces

job_store = EphemeralJobStore()
artifact_store = EphemeralArtifactStore()
video_provider = AgnesVideoProvider()
executor = JobExecutor(job_store, artifact_store, video_provider)


def generation_ready() -> bool:
    """Require the exact verified-free provider configuration and media tools."""
    try:
        video_provider.assert_zero_cost_enabled()
    except (ProviderDisabledError, PaidOrUnknownModelError):
        return False
    return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


@asynccontextmanager
async def lifespan(app: FastAPI):
    cleanup_orphan_workspaces()

    async def cleanup_loop() -> None:
        while True:
            await asyncio.sleep(30)
            job_store.cleanup_expired()
            artifact_store.cleanup_expired()

    task = asyncio.create_task(cleanup_loop())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        await executor.shutdown()
        artifact_store.cleanup_all()


class JobCreateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    aspect_ratio: Literal["16:9", "9:16", "1:1"] = "16:9"

    @field_validator("prompt")
    @classmethod
    def prompt_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Prompt must contain non-whitespace characters.")
        return cleaned


class JobStatusResponse(BaseModel):
    job_id: str
    status: Literal["queued", "processing", "completed", "failed", "cancelled"]
    created_at: float
    expires_at: float
    progress: int
    error_code: str | None = None
    download_url: str | None = None


app = FastAPI(
    title="Narova API",
    version="0.3.0",
    description="API for the Narova AI video studio.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def disable_response_caching(request, call_next):
    """Keep ephemeral job metadata and provider readiness out of browser caches."""
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store, private"
    response.headers["Pragma"] = "no-cache"
    return response


@app.get("/", tags=["system"])
async def root() -> dict[str, str]:
    return {"name": "Narova API", "status": "online", "docs": "/docs"}


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready", tags=["system"])
async def readiness() -> dict[str, object]:
    return {
        "status": "ready" if generation_ready() else "degraded",
        "api": True,
        "generation": generation_ready(),
        "checks": "configured" if generation_ready() else "provider_or_media_tools_unavailable",
        "media_tools": {
            "ffmpeg": shutil.which("ffmpeg") is not None,
            "ffprobe": shutil.which("ffprobe") is not None,
        },
    }


@app.get("/providers/status", tags=["providers"])
async def provider_status() -> dict[str, object]:
    provider = video_provider
    enabled = True
    reason = "Verified-free provider configuration is present."
    try:
        provider.assert_zero_cost_enabled()
    except (ProviderDisabledError, PaidOrUnknownModelError) as exc:
        enabled = False
        reason = str(exc)
    return {
        "provider": "agnes",
        "enabled": enabled,
        "model": ALLOWED_FREE_VIDEO_MODEL,
        "zero_cost_only": True,
        "generation_budget_usd": 0,
        "free_access_confirmed": settings.agnes_free_access_confirmed,
        "reason": reason,
        "note": "Configuration does not guarantee remaining provider quota.",
    }


@app.post(
    "/jobs",
    response_model=JobStatusResponse,
    status_code=status.HTTP_202_ACCEPTED,
    tags=["jobs"],
)
async def create_job(request: JobCreateRequest) -> JobStatusResponse:
    if not generation_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "generation_pipeline_unavailable",
                "message": (
                    "Generation requires confirmed $0 provider access and "
                    "available media tools. No job was created."
                ),
            },
        )
    try:
        job = await executor.submit(
            request.prompt,
            aspect_ratio=request.aspect_ratio,
        )
    except JobQueueFullError as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={"code": "generation_queue_full", "message": str(exc)},
        ) from exc
    except (ProviderDisabledError, PaidOrUnknownModelError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"code": "provider_not_verified_free", "message": str(exc)},
        ) from exc
    return JobStatusResponse(**job.public_view())


@app.get("/jobs/{job_id}", response_model=JobStatusResponse, tags=["jobs"])
async def get_job(job_id: str) -> JobStatusResponse:
    try:
        job = job_store.get(job_id)
    except JobNotFoundError as exc:
        raise HTTPException(
            status_code=404, detail={"code": "job_not_found"}
        ) from exc
    public_view = job.public_view()
    if job.status == "completed" and artifact_store.has(job_id):
        public_view["download_url"] = f"/jobs/{job_id}/download"
    return JobStatusResponse(**public_view)


@app.get("/jobs/{job_id}/download", tags=["jobs"])
async def download_job(job_id: str) -> FileResponse:
    try:
        job = job_store.get(job_id)
    except JobNotFoundError as exc:
        raise HTTPException(
            status_code=404, detail={"code": "job_not_found"}
        ) from exc
    if job.status != "completed":
        raise HTTPException(
            status_code=409,
            detail={"code": "job_not_completed"},
        )
    try:
        artifact = artifact_store.get(job_id)
    except ArtifactNotFoundError as exc:
        raise HTTPException(
            status_code=404, detail={"code": "video_artifact_not_found"}
        ) from exc
    return FileResponse(
        artifact.path,
        media_type="video/mp4",
        filename="narova-video.mp4",
        background=BackgroundTask(artifact_store.cleanup, job_id),
    )


@app.delete("/jobs/{job_id}", response_model=JobStatusResponse, tags=["jobs"])
async def cancel_job(job_id: str) -> JobStatusResponse:
    try:
        if executor.job_store is job_store and executor.has_task(job_id):
            job = await executor.cancel(job_id)
        else:
            job = job_store.cancel(job_id)
    except JobNotFoundError as exc:
        raise HTTPException(
            status_code=404, detail={"code": "job_not_found"}
        ) from exc
    except InvalidJobTransitionError as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": "job_not_cancellable", "message": str(exc)},
        ) from exc
    return JobStatusResponse(**job.public_view())
