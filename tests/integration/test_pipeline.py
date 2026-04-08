"""Integration tests for voice agent pipeline."""

import asyncio

import numpy as np
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from core.pipeline import PipelineConfig, VoiceAgentPipeline


class TestVoiceAgentPipeline:
    """Test pipeline orchestration."""
    
    @pytest.fixture
    def config(self):
        return PipelineConfig(
            sample_rate=16000,
            vad_threshold=0.5,
        )
    
    @pytest.fixture
    def pipeline(self, config):
        return VoiceAgentPipeline(config=config, session_id="test-session")
    
    def test_initialization(self, pipeline):
        assert pipeline.session_id == "test-session"
        assert pipeline._running is False
    
    @pytest.mark.asyncio
    async def test_start_stop(self, pipeline, mock_vad, mock_asr, mock_tts, mock_llm):
        with patch("models.vad.get_vad", return_value=mock_vad), \
             patch("models.asr.get_asr", return_value=mock_asr), \
             patch("models.tts.get_tts", return_value=mock_tts), \
             patch("llm.create_client", return_value=mock_llm):
            
            await pipeline.start()
            assert pipeline._running is True
            
            await pipeline.stop()
            assert pipeline._running is False
    
    @pytest.mark.asyncio
    async def test_start_twice_raises(self, pipeline, mock_vad, mock_asr, mock_tts, mock_llm):
        from core.exceptions import PipelineStateError
        
        with patch("models.vad.get_vad", return_value=mock_vad), \
             patch("models.asr.get_asr", return_value=mock_asr), \
             patch("models.tts.get_tts", return_value=mock_tts), \
             patch("llm.create_client", return_value=mock_llm):
            
            await pipeline.start()
            
            with pytest.raises(PipelineStateError):
                await pipeline.start()
            
            await pipeline.stop()
    
    @pytest.mark.asyncio
    async def test_process_without_start_raises(self, pipeline, sample_audio_bytes):
        from core.exceptions import PipelineStateError
        
        async def audio_gen():
            yield sample_audio_bytes
        
        with pytest.raises(PipelineStateError):
            async for _ in pipeline.process(audio_gen()):
                pass
