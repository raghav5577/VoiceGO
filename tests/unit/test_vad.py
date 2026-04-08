"""Unit tests for Voice Activity Detection."""

import numpy as np
import pytest
import torch
from unittest.mock import MagicMock, patch

from models.vad import SileroVAD, VADConfig, VADResult


class TestVADConfig:
    """Test VAD configuration."""
    
    def test_default_config(self):
        config = VADConfig()
        assert config.threshold == 0.5
        assert config.sample_rate == 16000
        assert config.min_silence_duration_ms == 600
    
    def test_custom_config(self):
        config = VADConfig(threshold=0.7, min_silence_duration_ms=800)
        assert config.threshold == 0.7
        assert config.min_silence_duration_ms == 800


class TestVADResult:
    """Test VAD result dataclass."""
    
    def test_result_creation(self):
        result = VADResult(is_speech=True, confidence=0.9, timestamp_ms=100.0)
        assert result.is_speech is True
        assert result.confidence == 0.9
        assert result.timestamp_ms == 100.0


class TestSileroVAD:
    """Test Silero VAD wrapper."""
    
    @pytest.fixture
    def vad(self):
        return SileroVAD(VADConfig(threshold=0.5))
    
    def test_initialization(self, vad):
        assert vad.config.threshold == 0.5
        assert vad._model is None  # Lazy loading
    
    def test_reset(self, vad):
        vad._in_speech = True
        vad._sample_count = 1000
        vad.reset()
        assert vad._in_speech is False
        assert vad._sample_count == 0
    
    def test_process_returns_vad_result(self, vad, sample_audio_16k):
        """Test that process returns correct result type with mocked model."""
        # Mock the model to avoid network dependency
        mock_model = MagicMock()
        mock_model.return_value = torch.tensor([0.7])  # Mock speech probability
        vad._model = mock_model
        
        chunk = sample_audio_16k[:512]
        result = vad.process(chunk)
        
        assert isinstance(result, VADResult)
        assert isinstance(result.is_speech, bool)
        assert 0.0 <= result.confidence <= 1.0
    
    def test_process_handles_mono_conversion(self, vad):
        """Test stereo to mono conversion with mocked model."""
        mock_model = MagicMock()
        mock_model.return_value = torch.tensor([0.3])
        vad._model = mock_model
        
        # Stereo audio
        stereo = np.random.randn(512, 2).astype(np.float32)
        result = vad.process(stereo)
        assert isinstance(result, VADResult)
    
    def test_process_handles_dtype_conversion(self, vad):
        """Test dtype conversion with mocked model."""
        mock_model = MagicMock()
        mock_model.return_value = torch.tensor([0.5])
        vad._model = mock_model
        
        # Float64 audio
        audio = np.random.randn(512).astype(np.float64)
        result = vad.process(audio)
        assert isinstance(result, VADResult)
