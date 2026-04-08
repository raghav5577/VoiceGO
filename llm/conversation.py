"""Conversation history management.

Maintains chat history with token counting and context window management.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal


@dataclass
class Message:
    """A single conversation message."""
    
    role: Literal["user", "assistant"]
    """Message role"""
    
    content: str
    """Message content"""
    
    language: str
    """Message language"""
    
    timestamp: datetime = field(default_factory=datetime.now)
    """Message timestamp"""
    
    def to_dict(self) -> dict:
        """Convert to dict for API."""
        return {
            "role": self.role,
            "content": self.content,
        }


class ConversationManager:
    """Manages conversation history per session.
    
    Features:
    - Token counting (approximate)
    - Context window pruning
    - Conversation summarization
    
    Example:
        ```python
        conv = ConversationManager(max_tokens=4000)
        
        conv.add_message("user", "नमस्ते", "hi")
        conv.add_message("assistant", "नमस्ते! आप कैसे हैं?", "hi")
        
        history = conv.get_history()
        ```
    """
    
    def __init__(
        self,
        max_tokens: int = 4000,
        max_messages: int = 20,
    ) -> None:
        """Initialize conversation manager.
        
        Args:
            max_tokens: Maximum tokens to keep in history
            max_messages: Maximum messages to keep
        """
        self.max_tokens = max_tokens
        self.max_messages = max_messages
        self._messages: list[Message] = []
        self._summary: str | None = None
    
    def add_message(
        self,
        role: Literal["user", "assistant"],
        content: str,
        language: str,
    ) -> None:
        """Add a message to history.
        
        Args:
            role: Message role
            content: Message content
            language: Message language
        """
        message = Message(
            role=role,
            content=content,
            language=language,
        )
        self._messages.append(message)
        
        # Prune if needed
        self._prune_history()
    
    def _prune_history(self) -> None:
        """Prune history to stay within limits."""
        # Remove oldest messages if over limit
        while len(self._messages) > self.max_messages:
            self._messages.pop(0)
        
        # Check token count (approximate)
        total_tokens = self._estimate_tokens()
        while total_tokens > self.max_tokens and len(self._messages) > 2:
            self._messages.pop(0)
            total_tokens = self._estimate_tokens()
    
    def _estimate_tokens(self) -> int:
        """Estimate total tokens in history.
        
        Uses rough approximation: ~4 chars per token.
        """
        total_chars = sum(len(m.content) for m in self._messages)
        return total_chars // 4
    
    def get_history(self) -> list[dict]:
        """Get history formatted for API.
        
        Returns:
            List of message dicts
        """
        return [m.to_dict() for m in self._messages]
    
    def get_summary(self) -> str | None:
        """Get conversation summary.
        
        Returns:
            Summary string or None
        """
        if len(self._messages) < 4:
            return None
        
        # Simple summary: recent topics
        recent = self._messages[-6:]
        topics = [m.content[:50] for m in recent if m.role == "user"]
        
        if topics:
            return f"Recent topics: {'; '.join(topics)}"
        return None
    
    def clear(self) -> None:
        """Clear conversation history."""
        self._messages.clear()
        self._summary = None
    
    @property
    def message_count(self) -> int:
        """Get number of messages."""
        return len(self._messages)
    
    @property
    def last_language(self) -> str:
        """Get language of last message."""
        if self._messages:
            return self._messages[-1].language
        return "hi"  # Default
