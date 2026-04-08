"""Async event system for pipeline component communication."""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Coroutine
from uuid import uuid4

from loguru import logger


class EventType(str, Enum):
    """Pipeline event types."""
    
    # Audio events
    AUDIO_CHUNK_RECEIVED = "audio_chunk_received"
    SPEECH_START = "speech_start"
    SPEECH_END = "speech_end"
    AUDIO_SEGMENT_READY = "audio_segment_ready"
    
    # ASR events
    TRANSCRIPTION_START = "transcription_start"
    TRANSCRIPTION_COMPLETE = "transcription_complete"
    LANGUAGE_DETECTED = "language_detected"
    
    # LLM events
    LLM_REQUEST_START = "llm_request_start"
    LLM_TOKEN_RECEIVED = "llm_token_received"
    LLM_RESPONSE_COMPLETE = "llm_response_complete"
    
    # TTS events
    TTS_SYNTHESIS_START = "tts_synthesis_start"
    TTS_CHUNK_READY = "tts_chunk_ready"
    TTS_SYNTHESIS_COMPLETE = "tts_synthesis_complete"
    
    # Pipeline events
    PIPELINE_START = "pipeline_start"
    PIPELINE_COMPLETE = "pipeline_complete"
    PIPELINE_ERROR = "pipeline_error"


@dataclass
class Event:
    """A pipeline event."""
    
    type: EventType
    """Event type"""
    
    data: dict[str, Any] = field(default_factory=dict)
    """Event payload"""
    
    session_id: str = ""
    """Associated session ID"""
    
    timestamp: datetime = field(default_factory=datetime.now)
    """Event timestamp"""
    
    event_id: str = field(default_factory=lambda: str(uuid4())[:8])
    """Unique event ID"""


# Type alias for event handlers
EventHandler = Callable[[Event], Coroutine[Any, Any, None]]


class EventEmitter:
    """Async event emitter for pipeline coordination.
    
    Thread-safe event emission and subscription management.
    
    Example:
        ```python
        emitter = EventEmitter()
        
        async def on_speech_end(event: Event):
            print(f"Speech ended: {event.data}")
        
        emitter.on(EventType.SPEECH_END, on_speech_end)
        
        await emitter.emit(Event(
            type=EventType.SPEECH_END,
            data={"duration_ms": 1500}
        ))
        ```
    """
    
    def __init__(self) -> None:
        """Initialize event emitter."""
        self._handlers: dict[EventType, list[EventHandler]] = {}
        self._lock = asyncio.Lock()
    
    def on(self, event_type: EventType, handler: EventHandler) -> None:
        """Subscribe to an event type.
        
        Args:
            event_type: Type of event to subscribe to
            handler: Async handler function
        """
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
        logger.debug(f"Handler registered for {event_type.value}")
    
    def off(self, event_type: EventType, handler: EventHandler) -> None:
        """Unsubscribe from an event type.
        
        Args:
            event_type: Type of event
            handler: Handler to remove
        """
        if event_type in self._handlers:
            try:
                self._handlers[event_type].remove(handler)
            except ValueError:
                pass
    
    async def emit(self, event: Event) -> None:
        """Emit an event to all subscribers.
        
        Args:
            event: Event to emit
        """
        handlers = self._handlers.get(event.type, [])
        
        if not handlers:
            logger.debug(f"No handlers for {event.type.value}")
            return
        
        logger.debug(f"Emitting {event.type.value} to {len(handlers)} handlers")
        
        # Run handlers concurrently
        tasks = [handler(event) for handler in handlers]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Log any handler errors
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Event handler error: {result}")
    
    def clear(self) -> None:
        """Clear all event handlers."""
        self._handlers.clear()


# Global event emitter
_global_emitter: EventEmitter | None = None


def get_event_emitter() -> EventEmitter:
    """Get or create global event emitter."""
    global _global_emitter
    if _global_emitter is None:
        _global_emitter = EventEmitter()
    return _global_emitter
