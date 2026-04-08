"""Custom exception hierarchy for the voice agent.

This module defines all custom exceptions used throughout the application,
providing clear error categorization and helpful error messages.
"""

from typing import Any


class VoiceAgentError(Exception):
    """Base exception for all voice agent errors.
    
    Attributes:
        message: Human-readable error description
        details: Additional error context
    """
    
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        self.message = message
        self.details = details or {}
        super().__init__(self.message)
    
    def __str__(self) -> str:
        if self.details:
            return f"{self.message} | Details: {self.details}"
        return self.message


# Audio Processing Errors
class AudioError(VoiceAgentError):
    """Base exception for audio processing errors."""
    pass


class AudioFormatError(AudioError):
    """Invalid audio format or encoding."""
    pass


class AudioBufferError(AudioError):
    """Error in audio buffering or streaming."""
    pass


# VAD Errors
class VADError(VoiceAgentError):
    """Voice Activity Detection errors."""
    pass


class VADModelError(VADError):
    """VAD model loading or inference error."""
    pass


# ASR Errors
class ASRError(VoiceAgentError):
    """Base exception for ASR errors."""
    pass


class ASRModelError(ASRError):
    """ASR model loading error."""
    pass


class ASRInferenceError(ASRError):
    """ASR transcription error."""
    pass


class LanguageDetectionError(ASRError):
    """Language identification error."""
    pass


# TTS Errors
class TTSError(VoiceAgentError):
    """Base exception for TTS errors."""
    pass


class TTSModelError(TTSError):
    """TTS model loading error."""
    pass


class TTSSynthesisError(TTSError):
    """TTS synthesis/generation error."""
    pass


class UnsupportedLanguageError(TTSError):
    """Language not supported for synthesis."""
    
    def __init__(self, language: str, supported: list[str]) -> None:
        super().__init__(
            f"Language '{language}' not supported",
            details={"requested": language, "supported": supported}
        )


# LLM Errors
class LLMError(VoiceAgentError):
    """Base exception for LLM errors."""
    pass


class LLMConnectionError(LLMError):
    """Failed to connect to LLM API."""
    pass


class LLMRateLimitError(LLMError):
    """LLM API rate limit exceeded."""
    
    def __init__(self, retry_after: int | None = None) -> None:
        super().__init__(
            "Rate limit exceeded",
            details={"retry_after_seconds": retry_after}
        )


class LLMResponseError(LLMError):
    """Invalid or unexpected LLM response."""
    pass


class LLMTimeoutError(LLMError):
    """LLM request timed out."""
    pass


# Pipeline Errors
class PipelineError(VoiceAgentError):
    """Pipeline orchestration errors."""
    pass


class PipelineConfigError(PipelineError):
    """Invalid pipeline configuration."""
    pass


class PipelineStateError(PipelineError):
    """Invalid pipeline state transition."""
    pass


# Session Errors
class SessionError(VoiceAgentError):
    """Session management errors."""
    pass


class SessionNotFoundError(SessionError):
    """Session does not exist."""
    
    def __init__(self, session_id: str) -> None:
        super().__init__(
            f"Session not found: {session_id}",
            details={"session_id": session_id}
        )


class SessionLimitError(SessionError):
    """Maximum session limit reached."""
    
    def __init__(self, current: int, maximum: int) -> None:
        super().__init__(
            f"Session limit reached: {current}/{maximum}",
            details={"current": current, "maximum": maximum}
        )


# WebSocket Errors
class WebSocketError(VoiceAgentError):
    """WebSocket communication errors."""
    pass


class WebSocketConnectionError(WebSocketError):
    """WebSocket connection failed."""
    pass


class WebSocketProtocolError(WebSocketError):
    """Invalid WebSocket message protocol."""
    pass
