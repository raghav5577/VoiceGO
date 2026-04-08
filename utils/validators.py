"""Input validation utilities."""

from pathlib import Path
from typing import Any

import numpy as np

from core.exceptions import AudioFormatError


def validate_audio_array(
    audio: np.ndarray,
    expected_sample_rate: int = 16000,
    max_duration_seconds: float = 60.0,
    min_duration_seconds: float = 0.1,
) -> None:
    """Validate audio array format.
    
    Args:
        audio: Audio array to validate
        expected_sample_rate: Expected sample rate
        max_duration_seconds: Maximum allowed duration
        min_duration_seconds: Minimum required duration
    
    Raises:
        AudioFormatError: If validation fails
    """
    if not isinstance(audio, np.ndarray):
        raise AudioFormatError(
            f"Expected numpy array, got {type(audio).__name__}",
            details={"actual_type": type(audio).__name__},
        )
    
    if audio.ndim not in (1, 2):
        raise AudioFormatError(
            f"Expected 1D or 2D array, got {audio.ndim}D",
            details={"actual_dims": audio.ndim},
        )
    
    if len(audio) == 0:
        raise AudioFormatError("Empty audio array")
    
    # Check duration
    duration = len(audio) / expected_sample_rate
    
    if duration < min_duration_seconds:
        raise AudioFormatError(
            f"Audio too short: {duration:.2f}s < {min_duration_seconds}s",
            details={"duration": duration, "min_required": min_duration_seconds},
        )
    
    if duration > max_duration_seconds:
        raise AudioFormatError(
            f"Audio too long: {duration:.2f}s > {max_duration_seconds}s",
            details={"duration": duration, "max_allowed": max_duration_seconds},
        )


def validate_audio_file(
    path: Path,
    allowed_extensions: list[str] | None = None,
) -> None:
    """Validate audio file exists and has correct format.
    
    Args:
        path: Path to audio file
        allowed_extensions: List of allowed extensions (default: wav, mp3, flac)
    
    Raises:
        AudioFormatError: If validation fails
    """
    allowed_extensions = allowed_extensions or [".wav", ".mp3", ".flac", ".ogg"]
    
    if not path.exists():
        raise AudioFormatError(
            f"Audio file not found: {path}",
            details={"path": str(path)},
        )
    
    if path.suffix.lower() not in allowed_extensions:
        raise AudioFormatError(
            f"Unsupported audio format: {path.suffix}",
            details={"extension": path.suffix, "allowed": allowed_extensions},
        )


def validate_language_code(
    language: str,
    supported_languages: list[str],
) -> str:
    """Validate and normalize language code.
    
    Args:
        language: Language code to validate
        supported_languages: List of supported language codes
    
    Returns:
        Normalized language code
    
    Raises:
        ValueError: If language not supported
    """
    language = language.lower().strip()
    
    if language not in supported_languages:
        raise ValueError(
            f"Unsupported language: {language}. "
            f"Supported: {supported_languages}"
        )
    
    return language


def validate_text_input(
    text: str,
    min_length: int = 1,
    max_length: int = 5000,
) -> str:
    """Validate text input.
    
    Args:
        text: Text to validate
        min_length: Minimum text length
        max_length: Maximum text length
    
    Returns:
        Cleaned text
    
    Raises:
        ValueError: If validation fails
    """
    text = text.strip()
    
    if len(text) < min_length:
        raise ValueError(f"Text too short: {len(text)} < {min_length}")
    
    if len(text) > max_length:
        raise ValueError(f"Text too long: {len(text)} > {max_length}")
    
    return text
