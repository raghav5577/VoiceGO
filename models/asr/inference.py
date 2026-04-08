"""ASR inference wrapper supporting both PyTorch and ONNX models."""

import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import torch
from loguru import logger
from transformers import WhisperForConditionalGeneration, WhisperProcessor


@dataclass
class ASRConfig:
    """ASR configuration."""
    
    model_name: str = "openai/whisper-small"
    """Hugging Face model name or local path"""
    
    device: str = "cpu"
    """Device to run inference on"""
    
    use_onnx: bool = False
    """Use ONNX runtime for inference"""
    
    onnx_path: Path | None = None
    """Path to ONNX model file"""
    
    language: str | None = None
    """Force specific language (None for auto-detect)"""
    
    task: Literal["transcribe", "translate"] = "transcribe"
    """ASR task"""
    
    beam_size: int = 5
    """Beam search size"""
    
    return_timestamps: bool = False
    """Return word-level timestamps"""


@dataclass
class ASRResult:
    """ASR transcription result."""
    
    text: str
    """Transcribed text"""
    
    language: str
    """Detected or specified language code"""
    
    confidence: float
    """Average token confidence (0.0-1.0)"""
    
    duration_seconds: float
    """Audio duration in seconds"""
    
    timestamps: list[dict] | None = None
    """Word-level timestamps if requested"""


class WhisperASR:
    """Whisper ASR inference wrapper.
    
    Supports both PyTorch and ONNX inference with automatic language detection.
    
    Example:
        ```python
        asr = WhisperASR()
        result = asr.transcribe(audio_array)
        print(f"[{result.language}] {result.text}")
        ```
    """
    
    def __init__(self, config: ASRConfig | None = None) -> None:
        """Initialize ASR model.
        
        Args:
            config: ASR configuration (uses defaults if None)
        """
        self.config = config or ASRConfig()
        self._model = None
        self._processor = None
        self._onnx_session = None
        self._lock = threading.Lock()
        
        logger.info(f"Initializing Whisper ASR: model={self.config.model_name}")
    
    def _load_model(self) -> None:
        """Lazy load the ASR model."""
        if self._processor is not None:
            return
        
        with self._lock:
            if self._processor is not None:
                return
            
            logger.info(f"Loading Whisper model: {self.config.model_name}")
            
            # Load processor (always needed)
            self._processor = WhisperProcessor.from_pretrained(self.config.model_name)
            
            if self.config.use_onnx and self.config.onnx_path:
                self._load_onnx_model()
            else:
                self._load_pytorch_model()
    
    def _load_pytorch_model(self) -> None:
        """Load PyTorch model."""
        self._model = WhisperForConditionalGeneration.from_pretrained(
            self.config.model_name,
            torch_dtype=torch.float32,
        )
        self._model.to(self.config.device)
        self._model.eval()
        logger.info(f"PyTorch model loaded on {self.config.device}")
    
    def _load_onnx_model(self) -> None:
        """Load ONNX model."""
        import onnxruntime as ort
        
        if not self.config.onnx_path or not self.config.onnx_path.exists():
            logger.warning("ONNX model not found, falling back to PyTorch")
            self._load_pytorch_model()
            return
        
        providers = ["CPUExecutionProvider"]
        if self.config.device == "cuda":
            providers.insert(0, "CUDAExecutionProvider")
        
        self._onnx_session = ort.InferenceSession(
            str(self.config.onnx_path),
            providers=providers,
        )
        logger.info(f"ONNX model loaded: {self.config.onnx_path}")
    
    def transcribe(
        self,
        audio: np.ndarray,
        sample_rate: int = 16000,
        language: str | None = None,
    ) -> ASRResult:
        """Transcribe audio to text.
        
        Args:
            audio: Audio samples (float32, normalized to [-1, 1])
            sample_rate: Audio sample rate (will be resampled to 16kHz if needed)
            language: Force specific language (overrides config)
        
        Returns:
            ASRResult with transcription and metadata
        
        Raises:
            ASRInferenceError: If transcription fails
        """
        from core.exceptions import ASRInferenceError
        
        self._load_model()
        
        # Prepare audio
        audio = self._prepare_audio(audio, sample_rate)
        duration_seconds = len(audio) / 16000
        
        # Get language
        target_language = language or self.config.language
        
        try:
            if self._onnx_session is not None:
                return self._transcribe_onnx(audio, target_language, duration_seconds)
            else:
                return self._transcribe_pytorch(audio, target_language, duration_seconds)
        except Exception as e:
            raise ASRInferenceError(
                f"Transcription failed: {e}",
                details={"duration": duration_seconds, "language": target_language},
            )
    
    def _prepare_audio(self, audio: np.ndarray, sample_rate: int) -> np.ndarray:
        """Prepare audio for inference."""
        # Convert to float32
        if audio.dtype != np.float32:
            audio = audio.astype(np.float32)
        
        # Convert to mono if needed
        if len(audio.shape) > 1:
            audio = audio.mean(axis=1)
        
        # Resample if needed
        if sample_rate != 16000:
            import librosa
            audio = librosa.resample(audio, orig_sr=sample_rate, target_sr=16000)
        
        return audio
    
    def _transcribe_pytorch(
        self,
        audio: np.ndarray,
        language: str | None,
        duration_seconds: float,
    ) -> ASRResult:
        """Transcribe using PyTorch model."""
        # Process input
        inputs = self._processor(
            audio,
            sampling_rate=16000,
            return_tensors="pt",
        )
        input_features = inputs.input_features.to(self.config.device)
        
        # Prepare generation kwargs
        gen_kwargs = {
            "max_new_tokens": 448,
            "num_beams": self.config.beam_size,
            "return_dict_in_generate": True,
            "output_scores": True,
        }
        
        if language:
            forced_decoder_ids = self._processor.get_decoder_prompt_ids(
                language=language,
                task=self.config.task,
            )
            gen_kwargs["forced_decoder_ids"] = forced_decoder_ids
        
        if self.config.return_timestamps:
            gen_kwargs["return_timestamps"] = True
        
        # Generate
        with torch.no_grad():
            output = self._model.generate(input_features, **gen_kwargs)
        
        # Decode
        transcription = self._processor.batch_decode(
            output.sequences,
            skip_special_tokens=True,
        )[0]
        
        # Detect language if not specified
        detected_language = language or self._detect_language(output.sequences[0])
        
        # Calculate confidence
        confidence = self._calculate_confidence(output)
        
        # Extract timestamps if requested
        timestamps = None
        if self.config.return_timestamps and hasattr(output, "segments"):
            timestamps = output.segments
        
        return ASRResult(
            text=transcription.strip(),
            language=detected_language,
            confidence=confidence,
            duration_seconds=duration_seconds,
            timestamps=timestamps,
        )
    
    def _transcribe_onnx(
        self,
        audio: np.ndarray,
        language: str | None,
        duration_seconds: float,
    ) -> ASRResult:
        """Transcribe using ONNX model."""
        # For ONNX, fall back to PyTorch model for now
        # Full ONNX pipeline requires optimum library
        logger.warning("ONNX inference not fully implemented, using PyTorch")
        return self._transcribe_pytorch(audio, language, duration_seconds)
    
    def _detect_language(self, tokens: torch.Tensor) -> str:
        """Detect language from generated tokens."""
        # Language tokens are at specific positions in Whisper
        # Default to Hindi if detection fails
        try:
            token_id = tokens[1].item()
            token = self._processor.tokenizer.decode([token_id])
            if token.startswith("<|") and token.endswith("|>"):
                return token[2:-2]
        except Exception:
            pass
        return "hi"  # Default to Hindi
    
    def _calculate_confidence(self, output) -> float:
        """Calculate average confidence from generation scores."""
        if not hasattr(output, "scores") or not output.scores:
            return 0.0
        
        try:
            probs = [torch.softmax(score, dim=-1).max().item() for score in output.scores]
            return sum(probs) / len(probs) if probs else 0.0
        except Exception:
            return 0.0


# Singleton instance
_default_asr: WhisperASR | None = None


def get_asr(config: ASRConfig | None = None) -> WhisperASR:
    """Get or create an ASR instance."""
    global _default_asr
    if _default_asr is None:
        _default_asr = WhisperASR(config)
    return _default_asr
