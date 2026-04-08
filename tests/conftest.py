"""Pytest configuration and fixtures."""

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import numpy as np
import pytest

# Test data directory
FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_audio_16k() -> np.ndarray:
    """Generate sample audio at 16kHz (1 second of sine wave)."""
    sample_rate = 16000
    duration = 1.0
    frequency = 440  # A4 note
    
    t = np.linspace(0, duration, int(sample_rate * duration), dtype=np.float32)
    audio = 0.5 * np.sin(2 * np.pi * frequency * t)
    
    return audio


@pytest.fixture
def sample_audio_bytes(sample_audio_16k) -> bytes:
    """Convert sample audio to PCM bytes."""
    audio_int16 = (sample_audio_16k * 32767).astype(np.int16)
    return audio_int16.tobytes()


@pytest.fixture
def sample_speech_audio() -> np.ndarray:
    """Generate audio that simulates speech (multiple frequencies)."""
    sample_rate = 16000
    duration = 2.0
    
    t = np.linspace(0, duration, int(sample_rate * duration), dtype=np.float32)
    
    # Mix of frequencies to simulate speech
    audio = (
        0.3 * np.sin(2 * np.pi * 200 * t) +
        0.3 * np.sin(2 * np.pi * 400 * t) +
        0.2 * np.sin(2 * np.pi * 800 * t)
    )
    
    # Add envelope
    envelope = np.ones_like(t)
    envelope[:1000] = np.linspace(0, 1, 1000)
    envelope[-1000:] = np.linspace(1, 0, 1000)
    
    return (audio * envelope).astype(np.float32)


@pytest.fixture
def mock_vad():
    """Mock VAD module."""
    from models.vad import VADResult
    
    vad = MagicMock()
    vad.process.return_value = VADResult(
        is_speech=True,
        confidence=0.9,
        timestamp_ms=0.0,
    )
    vad.reset = MagicMock()
    
    return vad


@pytest.fixture
def mock_asr():
    """Mock ASR module."""
    from models.asr import ASRResult
    
    asr = MagicMock()
    asr.transcribe.return_value = ASRResult(
        text="नमस्ते, आप कैसे हैं?",
        language="hi",
        confidence=0.95,
        duration_seconds=2.0,
    )
    
    return asr


@pytest.fixture
def mock_tts():
    """Mock TTS module."""
    from models.tts import TTSResult
    
    tts = MagicMock()
    tts.synthesize.return_value = TTSResult(
        audio=np.zeros(16000, dtype=np.float32),
        sample_rate=16000,
        duration_seconds=1.0,
        text="नमस्ते",
        language="hi",
    )
    tts.synthesize_async = AsyncMock(return_value=tts.synthesize.return_value)
    tts.audio_to_pcm_bytes.return_value = b"\x00" * 32000
    
    return tts


@pytest.fixture
def mock_llm():
    """Mock LLM client."""
    from llm import LLMResponse
    
    llm = MagicMock()
    llm.generate = AsyncMock(return_value=LLMResponse(
        text="नमस्ते! मैं ठीक हूं।",
        finish_reason="stop",
        usage={},
    ))
    
    async def mock_stream(*args, **kwargs):
        tokens = ["नमस्ते", "!", " ", "मैं", " ", "ठीक", " ", "हूं", "।"]
        for token in tokens:
            yield token
    
    llm.stream = mock_stream
    
    return llm


@pytest.fixture
def mock_settings():
    """Mock application settings."""
    with patch("config.get_settings") as mock:
        settings = MagicMock()
        settings.log_level = "DEBUG"
        settings.supported_languages = ["hi", "en"]
        settings.server.host = "0.0.0.0"
        settings.server.port = 8000
        settings.server.cors_origins = ["*"]
        settings.llm.api_key = "test-key"
        mock.return_value = settings
        yield settings
