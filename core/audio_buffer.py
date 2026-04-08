"""Audio buffer management for streaming pipeline."""

import asyncio
from collections import deque
from dataclasses import dataclass
from typing import AsyncGenerator

import numpy as np
from loguru import logger


@dataclass
class AudioChunk:
    """A chunk of audio data."""
    
    data: np.ndarray
    """Audio samples (float32)"""
    
    sample_rate: int
    """Sample rate"""
    
    timestamp_ms: float
    """Timestamp in milliseconds"""
    
    is_speech: bool = False
    """Whether this chunk contains speech"""


class AudioBuffer:
    """Ring buffer for streaming audio with speech detection.
    
    Accumulates audio chunks and yields complete speech segments.
    
    Example:
        ```python
        buffer = AudioBuffer(sample_rate=16000)
        
        async for segment in buffer.process_stream(audio_chunks):
            # segment is a complete speech segment
            transcription = await asr.transcribe(segment)
        ```
    """
    
    def __init__(
        self,
        sample_rate: int = 16000,
        chunk_duration_ms: int = 30,
        max_segment_duration_s: float = 30.0,
        pre_speech_buffer_ms: int = 300,
    ) -> None:
        """Initialize audio buffer.
        
        Args:
            sample_rate: Audio sample rate
            chunk_duration_ms: Duration of each chunk in milliseconds
            max_segment_duration_s: Maximum speech segment duration
            pre_speech_buffer_ms: Audio to keep before speech start
        """
        self.sample_rate = sample_rate
        self.chunk_duration_ms = chunk_duration_ms
        self.max_segment_duration_s = max_segment_duration_s
        self.pre_speech_buffer_ms = pre_speech_buffer_ms
        
        # Calculate sizes
        self.chunk_size = int(sample_rate * chunk_duration_ms / 1000)
        self.max_segment_samples = int(sample_rate * max_segment_duration_s)
        self.pre_speech_samples = int(sample_rate * pre_speech_buffer_ms / 1000)
        
        # Buffers
        self._pre_buffer: deque[np.ndarray] = deque(
            maxlen=self.pre_speech_samples // self.chunk_size + 1
        )
        self._speech_buffer: list[np.ndarray] = []
        self._in_speech = False
        self._total_samples = 0
        
        logger.debug(f"AudioBuffer initialized: chunk_size={self.chunk_size}")
    
    def add_chunk(self, chunk: AudioChunk) -> np.ndarray | None:
        """Add an audio chunk to the buffer.
        
        Args:
            chunk: Audio chunk to add
        
        Returns:
            Complete speech segment if ready, None otherwise
        """
        if chunk.is_speech:
            if not self._in_speech:
                # Speech started - include pre-buffer
                self._in_speech = True
                self._speech_buffer = list(self._pre_buffer)
                logger.debug("Speech started")
            
            self._speech_buffer.append(chunk.data)
            self._total_samples += len(chunk.data)
            
            # Check max duration
            if self._total_samples >= self.max_segment_samples:
                return self._flush_segment()
        else:
            if self._in_speech:
                # Speech ended - return segment
                return self._flush_segment()
            else:
                # No speech - add to pre-buffer
                self._pre_buffer.append(chunk.data)
        
        return None
    
    def _flush_segment(self) -> np.ndarray | None:
        """Flush current speech segment."""
        if not self._speech_buffer:
            return None
        
        # Concatenate all chunks
        segment = np.concatenate(self._speech_buffer)
        
        # Reset state
        self._speech_buffer = []
        self._in_speech = False
        self._total_samples = 0
        
        logger.debug(f"Segment ready: {len(segment)} samples")
        return segment
    
    async def process_stream(
        self,
        audio_stream: AsyncGenerator[AudioChunk, None],
    ) -> AsyncGenerator[np.ndarray, None]:
        """Process streaming audio and yield speech segments.
        
        Args:
            audio_stream: Async generator of audio chunks
        
        Yields:
            Complete speech segments
        """
        async for chunk in audio_stream:
            segment = self.add_chunk(chunk)
            if segment is not None:
                yield segment
        
        # Flush any remaining audio
        final = self._flush_segment()
        if final is not None:
            yield final
    
    def reset(self) -> None:
        """Reset buffer state."""
        self._pre_buffer.clear()
        self._speech_buffer = []
        self._in_speech = False
        self._total_samples = 0
