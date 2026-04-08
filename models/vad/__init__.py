"""Voice Activity Detection module."""

from models.vad.silero_vad import SileroVAD, VADConfig, VADResult, get_vad

__all__ = ["SileroVAD", "VADConfig", "VADResult", "get_vad"]
