"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.providers import build_default_router

settings = get_settings()

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

provider_router = build_default_router()


@app.get("/api/providers/status")
async def provider_status() -> dict[str, object]:
    """Return provider health, cooldown, and usage status."""

    return provider_router.status()


@app.get("/api/health")
async def health() -> dict[str, str]:
    """Return service health and the configured application name."""

    return {"status": "ok", "app_name": settings.app_name}
