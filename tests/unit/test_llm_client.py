"""Unit tests for LLM client."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from llm import ConversationManager, GeminiClient, GeminiConfig, Message


class TestConversationManager:
    """Test conversation history management."""
    
    @pytest.fixture
    def manager(self):
        return ConversationManager(max_tokens=1000, max_messages=10)
    
    def test_add_message(self, manager):
        manager.add_message("user", "नमस्ते", "hi")
        assert manager.message_count == 1
        assert manager.last_language == "hi"
    
    def test_get_history(self, manager):
        manager.add_message("user", "Hello", "en")
        manager.add_message("assistant", "Hi there!", "en")
        
        history = manager.get_history()
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"
    
    def test_prune_by_message_count(self):
        manager = ConversationManager(max_messages=3)
        
        for i in range(5):
            manager.add_message("user", f"Message {i}", "en")
        
        assert manager.message_count == 3
    
    def test_clear(self, manager):
        manager.add_message("user", "Hello", "en")
        manager.clear()
        assert manager.message_count == 0


class TestMessage:
    """Test Message dataclass."""
    
    def test_to_dict(self):
        msg = Message(role="user", content="Hello", language="en")
        d = msg.to_dict()
        assert d["role"] == "user"
        assert d["content"] == "Hello"


class TestGeminiConfig:
    """Test Gemini configuration."""
    
    def test_default_config(self):
        config = GeminiConfig()
        assert config.model_name == "gemini-1.5-pro"
        assert config.max_tokens == 1024
        assert config.temperature == 0.7
    
    def test_custom_config(self):
        config = GeminiConfig(api_key="test", temperature=0.5)
        assert config.api_key == "test"
        assert config.temperature == 0.5
