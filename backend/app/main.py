from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.providers.agnes_video import (
    ALLOWED_FREE_VIDEO_MODEL,
    AgnesVideoProvider,
    PaidOrUnknownModelError,
    ProviderDisabledError,
)
from app.settings import settings

app = FastAPI(
    title="Narova API",
    version="0.2.0",
    description="API for the Narova AI video studio.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/", tags=["system"])
async def root() -> dict[str, str]:
    return {"name": "Narova API", "status": "online", "docs": "/docs"}


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready", tags=["system"])
async def readiness() -> dict[str, str]:
    return {"status": "ready", "checks": "not_configured"}


@app.get("/providers/status", tags=["providers"])
async def provider_status() -> dict[str, object]:
    provider = AgnesVideoProvider()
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
