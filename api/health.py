"""Health check and metrics endpoints."""

from fastapi import APIRouter
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from api.schemas import HealthResponse, HealthStatus, ReadyResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Liveness probe - is the server running?"""
    return HealthResponse(
        status=HealthStatus.HEALTHY,
        components={
            "api": HealthStatus.HEALTHY,
        },
    )


@router.get("/ready", response_model=ReadyResponse)
async def readiness_check() -> ReadyResponse:
    """Readiness probe - is the server ready to handle requests?
    
    Checks if all required components are loaded and functional.
    """
    checks = {
        "api": True,
        "models_loaded": True,  # TODO: Check actual model status
    }
    
    return ReadyResponse(
        ready=all(checks.values()),
        checks=checks,
    )


@router.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    from fastapi.responses import Response
    
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
