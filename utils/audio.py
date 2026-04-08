"""Audio processing utilities."""

from pathlib import Path
from typing import Literal

import numpy as np
from loguru import logger


def pcm_to_float(pcm_bytes: bytes, dtype: Literal["int16", "int32"] = "int16") -> np.ndarray:
    """Convert PCM bytes to float32 numpy array.
    
    Args:
        pcm_bytes: Raw PCM audio bytes
        dtype: PCM data type (int16 or int32)
    
    Returns:
        Normalized float32 array in range [-1, 1]
    """
    if dtype == "int16":
        audio = np.frombuffer(pcm_bytes, dtype=np.int16)
        return audio.astype(np.float32) / 32768.0
    elif dtype == "int32":
        audio = np.frombuffer(pcm_bytes, dtype=np.int32)
        return audio.astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported dtype: {dtype}")


def float_to_pcm(audio: np.ndarray, dtype: Literal["int16", "int32"] = "int16") -> bytes:
    """Convert float32 numpy array to PCM bytes.
    
    Args:
        audio: Float32 audio array (expected range [-1, 1])
        dtype: Target PCM data type
    
    Returns:
        PCM audio bytes
    """
    # Clip to valid range
    audio = np.clip(audio, -1.0, 1.0)
    
    if dtype == "int16":
        audio_int = (audio * 32767).astype(np.int16)
    elif dtype == "int32":
        audio_int = (audio * 2147483647).astype(np.int32)
    else:
        raise ValueError(f"Unsupported dtype: {dtype}")
    
    return audio_int.tobytes()


def resample(
    audio: np.ndarray,
    orig_sr: int,
    target_sr: int,
) -> np.ndarray:
    """Resample audio to target sample rate.
    
    Args:
        audio: Input audio array
        orig_sr: Original sample rate
        target_sr: Target sample rate
    
    Returns:
        Resampled audio array
    """
    if orig_sr == target_sr:
        return audio
    
    import librosa
    return librosa.resample(audio, orig_sr=orig_sr, target_sr=target_sr)


def normalize_volume(
    audio: np.ndarray,
    target_db: float = -3.0,
) -> np.ndarray:
    """Normalize audio volume to target dB level.
    
    Args:
        audio: Input audio array
        target_db: Target peak level in dB (default: -3 dB)
    
    Returns:
        Normalized audio array
    """
    peak = np.max(np.abs(audio))
    if peak == 0:
        return audio
    
    target_peak = 10 ** (target_db / 20)
    return audio * (target_peak / peak)


def trim_silence(
    audio: np.ndarray,
    threshold_db: float = -40.0,
    frame_length: int = 2048,
    hop_length: int = 512,
) -> np.ndarray:
    """Trim leading and trailing silence from audio.
    
    Args:
        audio: Input audio array
        threshold_db: Silence threshold in dB
        frame_length: Frame length for analysis
        hop_length: Hop length for analysis
    
    Returns:
        Trimmed audio array
    """
    import librosa
    
    trimmed, _ = librosa.effects.trim(
        audio,
        top_db=-threshold_db,
        frame_length=frame_length,
        hop_length=hop_length,
    )
    return trimmed


def get_audio_duration(audio: np.ndarray, sample_rate: int) -> float:
    """Get audio duration in seconds.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
    
    Returns:
        Duration in seconds
    """
    return len(audio) / sample_rate


def load_audio(
    path: Path | str,
    sample_rate: int = 16000,
    mono: bool = True,
) -> np.ndarray:
    """Load audio file.
    
    Args:
        path: Path to audio file
        sample_rate: Target sample rate
        mono: Convert to mono
    
    Returns:
        Audio array
    """
    import librosa
    
    audio, _ = librosa.load(path, sr=sample_rate, mono=mono)
    return audio


def save_audio(
    path: Path | str,
    audio: np.ndarray,
    sample_rate: int = 16000,
) -> None:
    """Save audio to file.
    
    Args:
        path: Output path
        audio: Audio array
        sample_rate: Sample rate
    """
    import soundfile as sf
    
    sf.write(path, audio, sample_rate)
    logger.debug(f"Saved audio to {path}")
