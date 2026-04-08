"""API schemas and models."""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class HealthStatus(str, Enum):
    """Health check status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class HealthResponse(BaseModel):
    """Health check response."""
    status: HealthStatus
    version: str = "0.1.0"
    timestamp: datetime = Field(default_factory=datetime.now)
    components: dict[str, HealthStatus] = Field(default_factory=dict)


class ReadyResponse(BaseModel):
    """Readiness check response."""
    ready: bool
    checks: dict[str, bool] = Field(default_factory=dict)


class SessionInfo(BaseModel):
    """WebSocket session information."""
    session_id: str
    connected_at: datetime
    language: str = "hi"
    message_count: int = 0


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: str | None = None
    error_code: str | None = None


class TranscriptionEvent(BaseModel):
    """Real-time transcription event (for WebSocket)."""
    type: str = "transcription"
    text: str
    language: str
    is_final: bool = True
    timestamp: datetime = Field(default_factory=datetime.now)


class ResponseEvent(BaseModel):
    """LLM response event (for WebSocket)."""
    type: str = "response"
    text: str
    language: str
    timestamp: datetime = Field(default_factory=datetime.now)
