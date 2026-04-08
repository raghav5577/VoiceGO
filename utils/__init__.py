"""Utility functions and helpers."""

from utils.audio import (
    float_to_pcm,
    get_audio_duration,
    load_audio,
    normalize_volume,
    pcm_to_float,
    resample,
    save_audio,
    trim_silence,
)
from utils.metrics import (
    ACTIVE_SESSIONS,
    PIPELINE_STAGE_LATENCY,
    REQUEST_COUNT,
    REQUEST_LATENCY,
    LatencyTracker,
    record_request,
    track_latency,
    update_active_sessions,
)
from utils.validators import (
    validate_audio_array,
    validate_audio_file,
    validate_language_code,
    validate_text_input,
)

__all__ = [
    # Audio
    "pcm_to_float",
    "float_to_pcm",
    "resample",
    "normalize_volume",
    "trim_silence",
    "get_audio_duration",
    "load_audio",
    "save_audio",
    # Metrics
    "LatencyTracker",
    "track_latency",
    "record_request",
    "update_active_sessions",
    "REQUEST_COUNT",
    "REQUEST_LATENCY",
    "PIPELINE_STAGE_LATENCY",
    "ACTIVE_SESSIONS",
    # Validators
    "validate_audio_array",
    "validate_audio_file",
    "validate_language_code",
    "validate_text_input",
]
