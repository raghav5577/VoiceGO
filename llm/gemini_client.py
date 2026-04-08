"""Async Gemini API client with streaming and retry support."""

import asyncio
from dataclasses import dataclass, field
from typing import AsyncGenerator

import google.generativeai as genai
from loguru import logger
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)


@dataclass
class GeminiConfig:
    """Gemini API configuration."""
    
    api_key: str = ""
    """Gemini API key"""
    
    model_name: str = "gemini-1.5-pro"
    """Model name to use"""
    
    max_tokens: int = 1024
    """Maximum response tokens"""
    
    temperature: float = 0.7
    """Sampling temperature"""
    
    timeout_seconds: int = 30
    """Request timeout"""
    
    max_retries: int = 3
    """Maximum retry attempts"""


@dataclass
class LLMResponse:
    """LLM response container."""
    
    text: str
    """Response text"""
    
    finish_reason: str
    """Why generation stopped"""
    
    usage: dict = field(default_factory=dict)
    """Token usage statistics"""


class GeminiClient:
    """Async Gemini API client with streaming support.
    
    Features:
    - Async streaming responses
    - Automatic retry with exponential backoff
    - Connection pooling
    - Graceful error handling
    
    Example:
        ```python
        client = GeminiClient(config)
        
        # Streaming response
        async for token in client.stream("Hello, how are you?"):
            print(token, end="", flush=True)
        
        # Complete response
        response = await client.generate("What is AI?")
        print(response.text)
        ```
    """
    
    def __init__(self, config: GeminiConfig) -> None:
        """Initialize Gemini client.
        
        Args:
            config: Client configuration
        """
        self.config = config
        self._model = None
        
        if config.api_key:
            genai.configure(api_key=config.api_key)
            logger.info(f"Gemini client initialized: model={config.model_name}")
        else:
            logger.warning("No API key provided - client will fail on requests")
    
    def _get_model(self):
        """Get or create model instance."""
        if self._model is None:
            self._model = genai.GenerativeModel(
                model_name=self.config.model_name,
                generation_config={
                    "max_output_tokens": self.config.max_tokens,
                    "temperature": self.config.temperature,
                },
            )
        return self._model
    
    @retry(
        retry=retry_if_exception_type((TimeoutError, ConnectionError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        history: list[dict] | None = None,
    ) -> LLMResponse:
        """Generate a complete response.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system instruction
            history: Conversation history
        
        Returns:
            Complete LLM response
        
        Raises:
            LLMConnectionError: Connection failed
            LLMResponseError: Invalid response
            LLMTimeoutError: Request timed out
        """
        from core.exceptions import LLMConnectionError, LLMResponseError, LLMTimeoutError
        
        model = self._get_model()
        
        # Build messages
        messages = self._build_messages(prompt, system_prompt, history)
        
        try:
            # Create chat session
            chat = model.start_chat(history=messages[:-1] if len(messages) > 1 else [])
            
            # Generate response with timeout
            response = await asyncio.wait_for(
                asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: chat.send_message(messages[-1]["parts"][0]),
                ),
                timeout=self.config.timeout_seconds,
            )
            
            finish = "unknown"
            if response.candidates:
                finish = str(response.candidates[0].finish_reason)
            return LLMResponse(
                text=response.text,
                finish_reason=finish,
                usage={},
            )
            
        except asyncio.TimeoutError:
            raise LLMTimeoutError(
                f"Request timed out after {self.config.timeout_seconds}s",
                details={"timeout": self.config.timeout_seconds},
            )
        except Exception as e:
            if "rate" in str(e).lower():
                from core.exceptions import LLMRateLimitError
                raise LLMRateLimitError()
            raise LLMResponseError(f"Generation failed: {e}")
    
    async def stream(
        self,
        prompt: str,
        system_prompt: str | None = None,
        history: list[dict] | None = None,
    ) -> AsyncGenerator[str, None]:
        """Stream response tokens.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system instruction
            history: Conversation history
        
        Yields:
            Response text chunks
        """
        from core.exceptions import LLMConnectionError, LLMResponseError
        
        model = self._get_model()
        
        # Build messages
        messages = self._build_messages(prompt, system_prompt, history)
        
        try:
            # Create chat session
            chat = model.start_chat(history=messages[:-1] if len(messages) > 1 else [])
            
            # Stream response
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: chat.send_message(
                    messages[-1]["parts"][0],
                    stream=True,
                ),
            )
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
                    
        except Exception as e:
            logger.error(f"Streaming failed: {e}")
            raise LLMResponseError(f"Streaming failed: {e}")
    
    def _build_messages(
        self,
        prompt: str,
        system_prompt: str | None,
        history: list[dict] | None,
    ) -> list[dict]:
        """Build message list for API."""
        messages = []
        
        # Add system prompt as first user message
        if system_prompt:
            sys_msg = f"System: {system_prompt}\n\nPlease acknowledge."
            messages.append({
                "role": "user",
                "parts": [sys_msg],
            })
            messages.append({
                "role": "model",
                "parts": ["I understand and will follow the instructions."],
            })
        
        # Add history
        if history:
            for msg in history:
                role = "user" if msg.get("role") == "user" else "model"
                messages.append({
                    "role": role,
                    "parts": [msg.get("content", "")],
                })
        
        # Add current prompt
        messages.append({
            "role": "user",
            "parts": [prompt],
        })
        
        return messages


def create_client(config: GeminiConfig | None = None) -> GeminiClient:
    """Create a Gemini client.
    
    Args:
        config: Client configuration
    
    Returns:
        Configured GeminiClient
    """
    if config is None:
        from config import get_settings
        settings = get_settings()
        config = GeminiConfig(
            api_key=settings.llm.api_key,
            model_name=settings.llm.model_name,
            max_tokens=settings.llm.max_tokens,
            temperature=settings.llm.temperature,
            timeout_seconds=settings.llm.timeout_seconds,
        )
    
    return GeminiClient(config)
