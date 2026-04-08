"""Text-to-Speech module."""

from models.tts.text_chunker import TextChunk, TextChunker
from models.tts.xtts_wrapper import TTSConfig, TTSResult, XTTSWrapper, get_tts

__all__ = [
    "XTTSWrapper",
    "TTSConfig",
    "TTSResult",
    "get_tts",
    "TextChunker",
    "TextChunk",
]
