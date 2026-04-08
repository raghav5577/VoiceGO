"""XTTSv2 Text-to-Speech wrapper.

Provides multilingual speech synthesis with streaming support.
"""

import io
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import AsyncGenerator, Generator

import numpy as np
import torch
from loguru import logger


@dataclass
class TTSConfig:
    """TTS configuration."""
    
    model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"
    """Coqui TTS model name"""
    
    device: str = "cpu"
    """Device for inference"""
    
    speaker_wav: Path | None = None
    """Reference audio for voice cloning"""
    
    sample_rate: int = 24000
    """Output sample rate (XTTS native rate)"""
    
    output_sample_rate: int = 16000
    """Target output sample rate"""
    
    speed: float = 1.0
    """Speech speed multiplier"""


@dataclass
class TTSResult:
    """TTS synthesis result."""
    
    audio: np.ndarray
    """Audio samples (float32)"""
    
    sample_rate: int
    """Audio sample rate"""
    
    duration_seconds: float
    """Audio duration"""
    
    text: str
    """Synthesized text"""
    
    language: str
    """Synthesis language"""


# Language code mapping for XTTS
XTTS_LANGUAGE_MAP = {
    "hi": "hi",
    "en": "en",
    "ta": "ta",
    "te": "te",
    "bn": "bn",
}


class XTTSWrapper:
    """XTTSv2 TTS wrapper with streaming support.
    
    Example:
        ```python
        tts = XTTSWrapper()
        
        # Single synthesis
        result = tts.synthesize("नमस्ते, आप कैसे हैं?", language="hi")
        
        # Streaming synthesis
        for audio_chunk in tts.synthesize_stream(text_chunks):
            play_audio(audio_chunk)
        ```
    """
    
    def __init__(self, config: TTSConfig | None = None) -> None:
        """Initialize TTS model.
        
        Args:
            config: TTS configuration
        """
        self.config = config or TTSConfig()
        self._model = None
        self._lock = threading.Lock()
        self._speaker_embedding = None
        
        logger.info(f"Initializing XTTS: model={self.config.model_name}")
    
    def _load_model(self) -> None:
        """Lazy load the TTS model."""
        if self._model is not None:
            return
        
        with self._lock:
            if self._model is not None:
                return
            
            logger.info("Loading XTTS model (this may take a minute)...")
            
            from TTS.api import TTS
            
            self._model = TTS(
                model_name=self.config.model_name,
                progress_bar=True,
            )
            
            # Move to device if GPU available
            if self.config.device == "cuda" and torch.cuda.is_available():
                self._model.to(self.config.device)
            
            # Load speaker embedding if provided
            if self.config.speaker_wav and self.config.speaker_wav.exists():
                self._load_speaker_embedding()
            
            logger.info("XTTS model loaded")
    
    def _load_speaker_embedding(self) -> None:
        """Load speaker embedding from reference audio."""
        try:
            # XTTS can compute speaker embedding from reference audio
            logger.info(f"Loading speaker from: {self.config.speaker_wav}")
            # Speaker embedding is handled internally by TTS library
        except Exception as e:
            logger.error(f"Failed to load speaker embedding: {e}")
    
    def synthesize(
        self,
        text: str,
        language: str = "hi",
        speaker_wav: Path | None = None,
    ) -> TTSResult:
        """Synthesize speech from text.
        
        Args:
            text: Text to synthesize
            language: Language code (hi, en, etc.)
            speaker_wav: Optional reference audio for voice cloning
        
        Returns:
            TTSResult with audio and metadata
        
        Raises:
            TTSSynthesisError: If synthesis fails
        """
        from core.exceptions import TTSSynthesisError, UnsupportedLanguageError
        
        self._load_model()
        
        # Map language code
        xtts_lang = XTTS_LANGUAGE_MAP.get(language)
        if not xtts_lang:
            raise UnsupportedLanguageError(language, list(XTTS_LANGUAGE_MAP.keys()))
        
        # Use provided speaker or default
        ref_audio = speaker_wav or self.config.speaker_wav
        
        try:
            # Generate audio
            wav = self._model.tts(
                text=text,
                language=xtts_lang,
                speaker_wav=str(ref_audio) if ref_audio else None,
                speed=self.config.speed,
            )
            
            # Convert to numpy array
            if isinstance(wav, list):
                audio = np.array(wav, dtype=np.float32)
            else:
                audio = wav.astype(np.float32)
            
            # Resample if needed
            if self.config.output_sample_rate != self.config.sample_rate:
                audio = self._resample(
                    audio, self.config.sample_rate, self.config.output_sample_rate
                )
            
            duration = len(audio) / self.config.output_sample_rate
            
            return TTSResult(
                audio=audio,
                sample_rate=self.config.output_sample_rate,
                duration_seconds=duration,
                text=text,
                language=language,
            )
            
        except Exception as e:
            raise TTSSynthesisError(
                f"TTS synthesis failed: {e}",
                details={"text": text[:50], "language": language},
            )
    
    def synthesize_stream(
        self,
        text_chunks: Generator[str, None, None],
        language: str = "hi",
    ) -> Generator[TTSResult, None, None]:
        """Synthesize speech from streaming text.
        
        Args:
            text_chunks: Generator yielding text chunks
            language: Language code
        
        Yields:
            TTSResult for each synthesized chunk
        """
        for chunk in text_chunks:
            if chunk.strip():
                try:
                    result = self.synthesize(chunk, language=language)
                    yield result
                except Exception as e:
                    logger.error(f"Failed to synthesize chunk: {e}")
                    continue
    
    async def synthesize_async(
        self,
        text: str,
        language: str = "hi",
    ) -> TTSResult:
        """Async wrapper for synthesis.
        
        Args:
            text: Text to synthesize
            language: Language code
        
        Returns:
            TTSResult with audio
        """
        import asyncio
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.synthesize,
            text,
            language,
        )
    
    def _resample(
        self,
        audio: np.ndarray,
        orig_sr: int,
        target_sr: int,
    ) -> np.ndarray:
        """Resample audio to target sample rate."""
        import librosa
        return librosa.resample(audio, orig_sr=orig_sr, target_sr=target_sr)
    
    def audio_to_pcm_bytes(self, audio: np.ndarray) -> bytes:
        """Convert audio array to PCM bytes for streaming.
        
        Args:
            audio: Float32 audio array
        
        Returns:
            PCM bytes (16-bit signed integer)
        """
        # Convert to 16-bit PCM
        audio_int16 = (audio * 32767).astype(np.int16)
        return audio_int16.tobytes()


# Singleton
_default_tts: XTTSWrapper | None = None


def get_tts(config: TTSConfig | None = None) -> XTTSWrapper:
    """Get or create a TTS instance."""
    global _default_tts
    if _default_tts is None:
        _default_tts = XTTSWrapper(config)
    return _default_tts
