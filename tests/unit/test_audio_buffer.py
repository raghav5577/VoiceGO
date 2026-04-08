"""Unit tests for audio buffering."""

import numpy as np
import pytest

from core.audio_buffer import AudioBuffer, AudioChunk


class TestAudioChunk:
    """Test AudioChunk dataclass."""
    
    def test_creation(self, sample_audio_16k):
        chunk = AudioChunk(
            data=sample_audio_16k[:512],
            sample_rate=16000,
            timestamp_ms=0.0,
            is_speech=True,
        )
        assert len(chunk.data) == 512
        assert chunk.sample_rate == 16000
        assert chunk.is_speech is True


class TestAudioBuffer:
    """Test audio buffer for streaming."""
    
    @pytest.fixture
    def buffer(self):
        return AudioBuffer(sample_rate=16000, chunk_duration_ms=30)
    
    def test_initialization(self, buffer):
        assert buffer.sample_rate == 16000
        assert buffer.chunk_size == 480  # 30ms at 16kHz
    
    def test_add_non_speech_chunk(self, buffer, sample_audio_16k):
        chunk = AudioChunk(
            data=sample_audio_16k[:480],
            sample_rate=16000,
            timestamp_ms=0.0,
            is_speech=False,
        )
        result = buffer.add_chunk(chunk)
        assert result is None  # No segment yet
    
    def test_add_speech_chunks(self, buffer, sample_audio_16k):
        # Add multiple speech chunks
        for i in range(5):
            chunk = AudioChunk(
                data=sample_audio_16k[i*480:(i+1)*480],
                sample_rate=16000,
                timestamp_ms=i * 30.0,
                is_speech=True,
            )
            buffer.add_chunk(chunk)
        
        # End speech
        chunk = AudioChunk(
            data=sample_audio_16k[:480],
            sample_rate=16000,
            timestamp_ms=150.0,
            is_speech=False,
        )
        segment = buffer.add_chunk(chunk)
        
        assert segment is not None
        assert len(segment) > 480  # Multiple chunks
    
    def test_reset(self, buffer, sample_audio_16k):
        chunk = AudioChunk(
            data=sample_audio_16k[:480],
            sample_rate=16000,
            timestamp_ms=0.0,
            is_speech=True,
        )
        buffer.add_chunk(chunk)
        buffer.reset()
        
        assert buffer._in_speech is False
        assert buffer._total_samples == 0
