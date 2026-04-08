"""Text chunking for streaming TTS synthesis.

Splits text into sentences for incremental synthesis.
"""

import re
from dataclasses import dataclass


@dataclass
class TextChunk:
    """A chunk of text for TTS synthesis."""
    
    text: str
    """The text content"""
    
    is_complete: bool
    """Whether this is a complete sentence"""
    
    language: str
    """Detected/specified language"""


class TextChunker:
    """Multi-language text chunker for streaming TTS.
    
    Splits incoming text stream into sentences for incremental synthesis,
    minimizing time-to-first-audio.
    
    Example:
        ```python
        chunker = TextChunker()
        
        for token in llm_stream:
            chunks = chunker.add(token)
            for chunk in chunks:
                if chunk.is_complete:
                    audio = tts.synthesize(chunk.text)
        
        # Flush remaining text
        final = chunker.flush()
        ```
    """
    
    # Sentence-ending patterns for different languages
    SENTENCE_ENDINGS = {
        "en": r'[.!?]+',
        "hi": r'[।॥.!?]+',  # Hindi uses । (Devanagari Danda)
        "default": r'[.!?।॥]+',
    }
    
    # Minimum chunk length before splitting
    MIN_CHUNK_LENGTH = 10
    
    def __init__(
        self,
        language: str = "hi",
        min_chunk_length: int = 10,
        max_chunk_length: int = 200,
    ) -> None:
        """Initialize text chunker.
        
        Args:
            language: Target language for sentence splitting
            min_chunk_length: Minimum characters before splitting
            max_chunk_length: Maximum characters per chunk
        """
        self.language = language
        self.min_chunk_length = min_chunk_length
        self.max_chunk_length = max_chunk_length
        self._buffer = ""
        
        # Build regex pattern
        pattern = self.SENTENCE_ENDINGS.get(language, self.SENTENCE_ENDINGS["default"])
        self._sentence_pattern = re.compile(f'({pattern})')
    
    def add(self, text: str) -> list[TextChunk]:
        """Add text to buffer and return complete chunks.
        
        Args:
            text: New text to add
        
        Returns:
            List of complete text chunks ready for synthesis
        """
        self._buffer += text
        return self._extract_chunks()
    
    def _extract_chunks(self) -> list[TextChunk]:
        """Extract complete sentences from buffer."""
        chunks = []
        
        while len(self._buffer) >= self.min_chunk_length:
            # Look for sentence ending
            match = self._sentence_pattern.search(self._buffer)
            
            if match:
                end_pos = match.end()
                
                # Check if we have enough content
                if end_pos >= self.min_chunk_length:
                    sentence = self._buffer[:end_pos].strip()
                    self._buffer = self._buffer[end_pos:].lstrip()
                    
                    if sentence:
                        chunks.append(TextChunk(
                            text=sentence,
                            is_complete=True,
                            language=self.language,
                        ))
                else:
                    # Sentence too short, wait for more text
                    break
            
            elif len(self._buffer) >= self.max_chunk_length:
                # Force split at max length (find natural break point)
                split_pos = self._find_break_point(self._buffer[:self.max_chunk_length])
                chunk_text = self._buffer[:split_pos].strip()
                self._buffer = self._buffer[split_pos:].lstrip()
                
                if chunk_text:
                    chunks.append(TextChunk(
                        text=chunk_text,
                        is_complete=False,
                        language=self.language,
                    ))
            else:
                break
        
        return chunks
    
    def _find_break_point(self, text: str) -> int:
        """Find a natural break point in text."""
        # Prefer breaking at comma, semicolon, or space
        for char in [',', ';', ':', ' ']:
            pos = text.rfind(char)
            if pos > self.min_chunk_length:
                return pos + 1
        
        # Fall back to max length
        return len(text)
    
    def flush(self) -> TextChunk | None:
        """Flush remaining buffer content.
        
        Returns:
            Final text chunk or None if buffer is empty
        """
        if self._buffer.strip():
            chunk = TextChunk(
                text=self._buffer.strip(),
                is_complete=True,
                language=self.language,
            )
            self._buffer = ""
            return chunk
        return None
    
    def reset(self) -> None:
        """Reset chunker state."""
        self._buffer = ""
    
    @property
    def pending(self) -> str:
        """Get current buffer content."""
        return self._buffer
