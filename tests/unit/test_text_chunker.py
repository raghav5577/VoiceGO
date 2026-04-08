"""Unit tests for text chunking."""

import pytest

from models.tts import TextChunk, TextChunker


class TestTextChunker:
    """Test text chunker for streaming TTS."""
    
    @pytest.fixture
    def chunker(self):
        return TextChunker(language="hi", min_chunk_length=5)
    
    def test_initialization(self, chunker):
        assert chunker.language == "hi"
        assert chunker.min_chunk_length == 5
    
    def test_add_incomplete_text(self, chunker):
        chunks = chunker.add("नमस्ते")
        assert chunks == []  # No sentence ending
        assert chunker.pending == "नमस्ते"
    
    def test_add_complete_sentence_hindi(self, chunker):
        chunks = chunker.add("नमस्ते। आप कैसे हैं।")
        assert len(chunks) == 2
        assert chunks[0].text == "नमस्ते।"
        assert chunks[0].is_complete is True
        assert chunks[0].language == "hi"
    
    def test_add_complete_sentence_english(self):
        chunker = TextChunker(language="en", min_chunk_length=5)
        chunks = chunker.add("Hello. How are you?")
        assert len(chunks) == 2
        assert chunks[0].text == "Hello."
        assert chunks[1].text == "How are you?"
    
    def test_flush_remaining(self, chunker):
        chunker.add("नमस्ते")
        final = chunker.flush()
        assert final is not None
        assert final.text == "नमस्ते"
        assert chunker.pending == ""
    
    def test_flush_empty(self, chunker):
        final = chunker.flush()
        assert final is None
    
    def test_reset(self, chunker):
        chunker.add("नमस्ते")
        chunker.reset()
        assert chunker.pending == ""
    
    def test_max_chunk_length(self):
        chunker = TextChunker(min_chunk_length=5, max_chunk_length=20)
        # Long text without sentence ending
        chunks = chunker.add("a" * 30)
        assert len(chunks) >= 1
        for chunk in chunks:
            assert len(chunk.text) <= 20
