"""Silero Voice Activity Detection wrapper.

Thread-safe VAD implementation with configurable parameters.
"""

import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import torch
from loguru import logger


@dataclass
class VADConfig:
    """VAD configuration parameters."""
    
    threshold: float = 0.5
    """Speech probability threshold (0.0-1.0)"""
    
    min_speech_duration_ms: int = 250
    """Minimum speech duration to trigger detection"""
    
    min_silence_duration_ms: int = 600
    """Silence duration to end speech segment"""
    
    sample_rate: int = 16000
    """Audio sample rate (must be 16000 for Silero)"""
    
    window_size_samples: int = 512
    """Analysis window size"""
    
    speech_pad_ms: int = 30
    """Padding around speech segments"""


@dataclass
class VADResult:
    """VAD analysis result."""
    
    is_speech: bool
    """Whether speech is detected"""
    
    confidence: float
    """Speech probability (0.0-1.0)"""
    
    timestamp_ms: float
    """Timestamp in milliseconds"""


class SileroVAD:
    """Thread-safe Silero VAD wrapper.
    
    Example:
        ```python
        vad = SileroVAD()
        
        # Process audio chunks
        for chunk in audio_stream:
            result = vad.process(chunk)
            if result.is_speech:
                print(f"Speech detected: {result.confidence:.2f}")
        ```
    """
    
    def __init__(self, config: VADConfig | None = None) -> None:
        """Initialize VAD model.
        
        Args:
            config: VAD configuration (uses defaults if None)
        """
        self.config = config or VADConfig()
        self._model = None
        self._lock = threading.Lock()
        self._sample_count = 0
        self._speech_buffer: list[bool] = []
        
        # State for speech detection
        self._in_speech = False
        self._speech_start_sample = 0
        self._silence_samples = 0
        
        logger.info(f"Initializing Silero VAD: threshold={self.config.threshold}")
    
    def _load_model(self) -> None:
        """Lazy load the Silero VAD model."""
        if self._model is not None:
            return
        
        with self._lock:
            if self._model is not None:
                return
            
            logger.info("Loading Silero VAD model...")
            self._model, utils = torch.hub.load(
                repo_or_dir="snakers4/silero-vad",
                model="silero_vad",
                force_reload=False,
                trust_repo=True,
            )
            self._model.eval()
            logger.info("Silero VAD model loaded")
    
    def reset(self) -> None:
        """Reset VAD state for new audio stream."""
        with self._lock:
            self._sample_count = 0
            self._speech_buffer.clear()
            self._in_speech = False
            self._speech_start_sample = 0
            self._silence_samples = 0
            
            if self._model is not None:
                self._model.reset_states()
    
    def process(self, audio_chunk: np.ndarray) -> VADResult:
        """Process an audio chunk and detect speech.
        
        Args:
            audio_chunk: Audio samples (float32, normalized to [-1, 1])
        
        Returns:
            VAD result with speech detection and confidence
        
        Raises:
            ValueError: If audio format is invalid
        """
        self._load_model()
        
        # Validate input
        if audio_chunk.dtype != np.float32:
            audio_chunk = audio_chunk.astype(np.float32)
        
        if len(audio_chunk.shape) > 1:
            audio_chunk = audio_chunk.mean(axis=1)  # Convert to mono
        
        # Ensure proper length
        if len(audio_chunk) != self.config.window_size_samples:
            # Pad or truncate
            if len(audio_chunk) < self.config.window_size_samples:
                audio_chunk = np.pad(
                    audio_chunk,
                    (0, self.config.window_size_samples - len(audio_chunk)),
                )
            else:
                audio_chunk = audio_chunk[: self.config.window_size_samples]
        
        # Convert to tensor
        audio_tensor = torch.from_numpy(audio_chunk)
        
        # Run inference
        with torch.no_grad():
            speech_prob = self._model(audio_tensor, self.config.sample_rate).item()
        
        is_speech = speech_prob >= self.config.threshold
        
        # Calculate timestamp
        timestamp_ms = (self._sample_count / self.config.sample_rate) * 1000
        self._sample_count += len(audio_chunk)
        
        # Update speech state
        self._update_speech_state(is_speech)
        
        return VADResult(
            is_speech=self._in_speech,
            confidence=speech_prob,
            timestamp_ms=timestamp_ms,
        )
    
    def _update_speech_state(self, is_speech: bool) -> None:
        """Update internal speech detection state."""
        min_speech_samples = int(
            self.config.min_speech_duration_ms * self.config.sample_rate / 1000
        )
        min_silence_samples = int(
            self.config.min_silence_duration_ms * self.config.sample_rate / 1000
        )
        
        if is_speech:
            self._silence_samples = 0
            if not self._in_speech:
                # Check if we have enough consecutive speech
                self._speech_buffer.append(True)
                if len(self._speech_buffer) * self.config.window_size_samples >= min_speech_samples:
                    self._in_speech = True
                    self._speech_start_sample = self._sample_count
        else:
            self._speech_buffer.clear()
            if self._in_speech:
                self._silence_samples += self.config.window_size_samples
                if self._silence_samples >= min_silence_samples:
                    self._in_speech = False
    
    def get_speech_timestamps(
        self,
        audio: np.ndarray,
        return_seconds: bool = False,
    ) -> list[dict]:
        """Get speech timestamps from complete audio.
        
        Args:
            audio: Complete audio array
            return_seconds: Return timestamps in seconds (default: samples)
        
        Returns:
            List of dicts with 'start' and 'end' keys
        """
        self._load_model()
        self.reset()
        
        audio_tensor = torch.from_numpy(audio.astype(np.float32))
        
        with torch.no_grad():
            timestamps = self._model.get_speech_timestamps(
                audio_tensor,
                self.config.sample_rate,
                threshold=self.config.threshold,
                min_speech_duration_ms=self.config.min_speech_duration_ms,
                min_silence_duration_ms=self.config.min_silence_duration_ms,
                speech_pad_ms=self.config.speech_pad_ms,
                return_seconds=return_seconds,
            )
        
        return timestamps


# Singleton instance for convenience
_default_vad: SileroVAD | None = None


def get_vad(config: VADConfig | None = None) -> SileroVAD:
    """Get or create a VAD instance.
    
    Args:
        config: VAD configuration (ignored if instance exists)
    
    Returns:
        SileroVAD instance
    """
    global _default_vad
    if _default_vad is None:
        _default_vad = SileroVAD(config)
    return _default_vad
