"""Metrics and latency tracking utilities."""

import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Generator

from loguru import logger
from prometheus_client import Counter, Histogram, Gauge


# Prometheus metrics
REQUEST_COUNT = Counter(
    "voice_agent_requests_total",
    "Total number of requests",
    ["endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "voice_agent_request_latency_seconds",
    "Request latency in seconds",
    ["endpoint"],
    buckets=[0.1, 0.25, 0.5, 0.75, 1.0, 2.0, 5.0, 10.0],
)

PIPELINE_STAGE_LATENCY = Histogram(
    "voice_agent_pipeline_stage_latency_seconds",
    "Pipeline stage latency in seconds",
    ["stage"],
    buckets=[0.05, 0.1, 0.25, 0.5, 1.0, 2.0],
)

ACTIVE_SESSIONS = Gauge(
    "voice_agent_active_sessions",
    "Number of active WebSocket sessions",
)

ASR_WORD_ERROR_RATE = Histogram(
    "voice_agent_asr_wer",
    "ASR Word Error Rate",
    buckets=[0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0],
)


@dataclass
class LatencyTracker:
    """Track latency for pipeline stages."""
    
    stage: str
    start_time: float = 0.0
    end_time: float = 0.0
    
    @property
    def duration_ms(self) -> float:
        """Get duration in milliseconds."""
        return (self.end_time - self.start_time) * 1000
    
    @property
    def duration_seconds(self) -> float:
        """Get duration in seconds."""
        return self.end_time - self.start_time


@contextmanager
def track_latency(stage: str, log: bool = True) -> Generator[LatencyTracker, None, None]:
    """Context manager to track stage latency.
    
    Args:
        stage: Name of the pipeline stage
        log: Whether to log the latency
    
    Yields:
        LatencyTracker instance
    
    Example:
        ```python
        with track_latency("asr") as tracker:
            result = asr.transcribe(audio)
        print(f"ASR took {tracker.duration_ms:.2f}ms")
        ```
    """
    tracker = LatencyTracker(stage=stage)
    tracker.start_time = time.perf_counter()
    
    try:
        yield tracker
    finally:
        tracker.end_time = time.perf_counter()
        
        # Record Prometheus metric
        PIPELINE_STAGE_LATENCY.labels(stage=stage).observe(tracker.duration_seconds)
        
        if log:
            logger.debug(f"{stage} latency: {tracker.duration_ms:.2f}ms")


def record_request(endpoint: str, status: str, latency: float) -> None:
    """Record request metrics.
    
    Args:
        endpoint: API endpoint
        status: Response status (success/error)
        latency: Request latency in seconds
    """
    REQUEST_COUNT.labels(endpoint=endpoint, status=status).inc()
    REQUEST_LATENCY.labels(endpoint=endpoint).observe(latency)


def update_active_sessions(count: int) -> None:
    """Update active session count.
    
    Args:
        count: Current number of active sessions
    """
    ACTIVE_SESSIONS.set(count)
