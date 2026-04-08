"""Voice agent pipeline orchestration.

Coordinates VAD → ASR → LLM → TTS flow with async event handling.
"""

import asyncio
import time
from dataclasses import dataclass, field
from typing import AsyncGenerator
from uuid import uuid4

import numpy as np
from loguru import logger

from core.audio_buffer import AudioBuffer, AudioChunk
from core.events import Event, EventEmitter, EventType, get_event_emitter
from core.exceptions import PipelineError, PipelineStateError


@dataclass
class PipelineConfig:
    """Pipeline configuration."""
    
    sample_rate: int = 16000
    """Audio sample rate"""
    
    vad_threshold: float = 0.5
    """VAD speech threshold"""
    
    silence_duration_ms: int = 600
    """Silence duration to end speech"""
    
    max_segment_duration_s: float = 30.0
    """Maximum speech segment duration"""
    
    enable_streaming: bool = True
    """Enable streaming LLM and TTS"""


@dataclass
class PipelineMetrics:
    """Pipeline latency metrics."""
    
    vad_latency_ms: float = 0.0
    asr_latency_ms: float = 0.0
    llm_latency_ms: float = 0.0
    tts_latency_ms: float = 0.0
    total_latency_ms: float = 0.0
    
    def to_dict(self) -> dict:
        return {
            "vad_ms": round(self.vad_latency_ms, 2),
            "asr_ms": round(self.asr_latency_ms, 2),
            "llm_ms": round(self.llm_latency_ms, 2),
            "tts_ms": round(self.tts_latency_ms, 2),
            "total_ms": round(self.total_latency_ms, 2),
        }


class VoiceAgentPipeline:
    """Main voice agent pipeline.
    
    Orchestrates the full flow: Audio → VAD → ASR → LLM → TTS → Audio
    
    Example:
        ```python
        pipeline = VoiceAgentPipeline(config)
        await pipeline.start()
        
        async for audio_output in pipeline.process(audio_input_stream):
            send_to_client(audio_output)
        
        await pipeline.stop()
        ```
    """
    
    def __init__(
        self,
        config: PipelineConfig | None = None,
        session_id: str | None = None,
    ) -> None:
        """Initialize pipeline.
        
        Args:
            config: Pipeline configuration
            session_id: Unique session identifier
        """
        self.config = config or PipelineConfig()
        self.session_id = session_id or str(uuid4())[:8]
        
        self._emitter = get_event_emitter()
        self._audio_buffer = AudioBuffer(
            sample_rate=self.config.sample_rate,
            max_segment_duration_s=self.config.max_segment_duration_s,
        )
        
        self._vad = None
        self._asr = None
        self._llm = None
        self._tts = None
        
        self._running = False
        self._current_language = "hi"
        
        logger.info(f"Pipeline created: session={self.session_id}")
    
    async def start(self) -> None:
        """Start the pipeline and load models."""
        if self._running:
            raise PipelineStateError("Pipeline already running")
        
        logger.info(f"Starting pipeline: session={self.session_id}")
        
        # Lazy load components
        await self._load_components()
        
        self._running = True
        
        await self._emitter.emit(Event(
            type=EventType.PIPELINE_START,
            session_id=self.session_id,
        ))
    
    async def _load_components(self) -> None:
        """Load ML models (lazy initialization)."""
        from models.vad import get_vad, VADConfig
        from models.asr import get_asr, ASRConfig
        from models.tts import get_tts, TTSConfig
        from llm import create_client
        
        logger.info("Loading pipeline components...")
        
        # Load in parallel
        loop = asyncio.get_event_loop()
        
        self._vad = await loop.run_in_executor(
            None,
            get_vad,
            VADConfig(threshold=self.config.vad_threshold),
        )
        
        self._asr = await loop.run_in_executor(None, get_asr)
        self._tts = await loop.run_in_executor(None, get_tts)
        self._llm = create_client()
        
        logger.info("Pipeline components loaded")
    
    async def stop(self) -> None:
        """Stop the pipeline."""
        if not self._running:
            return
        
        self._running = False
        logger.info(f"Pipeline stopped: session={self.session_id}")
        
        await self._emitter.emit(Event(
            type=EventType.PIPELINE_COMPLETE,
            session_id=self.session_id,
        ))
    
    async def process(
        self,
        audio_stream: AsyncGenerator[bytes, None],
    ) -> AsyncGenerator[bytes, None]:
        """Process audio stream and yield responses.
        
        Args:
            audio_stream: Incoming audio bytes (PCM 16kHz mono)
        
        Yields:
            Response audio bytes
        """
        if not self._running:
            raise PipelineStateError("Pipeline not running")
        
        metrics = PipelineMetrics()
        
        async for audio_bytes in audio_stream:
            # Convert bytes to numpy
            audio = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            
            # VAD processing
            start_time = time.perf_counter()
            vad_result = self._vad.process(audio)
            metrics.vad_latency_ms = (time.perf_counter() - start_time) * 1000
            
            # Buffer audio
            chunk = AudioChunk(
                data=audio,
                sample_rate=self.config.sample_rate,
                timestamp_ms=vad_result.timestamp_ms,
                is_speech=vad_result.is_speech,
            )
            
            segment = self._audio_buffer.add_chunk(chunk)
            
            if segment is not None:
                # Speech segment ready - process full pipeline
                async for response_audio in self._process_segment(segment, metrics):
                    yield response_audio
    
    async def _process_segment(
        self,
        audio_segment: np.ndarray,
        metrics: PipelineMetrics,
    ) -> AsyncGenerator[bytes, None]:
        """Process a complete speech segment.
        
        Args:
            audio_segment: Speech audio
            metrics: Metrics to update
        
        Yields:
            Response audio bytes
        """
        start_total = time.perf_counter()
        
        try:
            # ASR
            start_time = time.perf_counter()
            asr_result = await asyncio.get_event_loop().run_in_executor(
                None,
                self._asr.transcribe,
                audio_segment,
                self.config.sample_rate,
            )
            metrics.asr_latency_ms = (time.perf_counter() - start_time) * 1000
            
            self._current_language = asr_result.language
            
            await self._emitter.emit(Event(
                type=EventType.TRANSCRIPTION_COMPLETE,
                session_id=self.session_id,
                data={"text": asr_result.text, "language": asr_result.language},
            ))
            
            logger.info(f"ASR: [{asr_result.language}] {asr_result.text}")
            
            if not asr_result.text.strip():
                return
            
            # LLM
            start_time = time.perf_counter()
            
            from llm import create_voice_agent_prompt
            system_prompt, user_prompt = create_voice_agent_prompt(
                user_message=asr_result.text,
                language=asr_result.language,
            )
            
            response_text = ""
            first_token_time = None
            
            async for token in self._llm.stream(user_prompt, system_prompt):
                if first_token_time is None:
                    first_token_time = time.perf_counter()
                    metrics.llm_latency_ms = (first_token_time - start_time) * 1000
                
                response_text += token
                
                # Emit token event
                await self._emitter.emit(Event(
                    type=EventType.LLM_TOKEN_RECEIVED,
                    session_id=self.session_id,
                    data={"token": token},
                ))
            
            logger.info(f"LLM: {response_text[:100]}...")
            
            # TTS
            start_time = time.perf_counter()
            
            tts_result = await self._tts.synthesize_async(
                text=response_text,
                language=asr_result.language,
            )
            
            metrics.tts_latency_ms = (time.perf_counter() - start_time) * 1000
            metrics.total_latency_ms = (time.perf_counter() - start_total) * 1000
            
            logger.info(f"Pipeline metrics: {metrics.to_dict()}")
            
            # Convert to bytes and yield
            audio_bytes = self._tts.audio_to_pcm_bytes(tts_result.audio)
            yield audio_bytes
            
        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            await self._emitter.emit(Event(
                type=EventType.PIPELINE_ERROR,
                session_id=self.session_id,
                data={"error": str(e)},
            ))
            raise PipelineError(f"Processing failed: {e}")
