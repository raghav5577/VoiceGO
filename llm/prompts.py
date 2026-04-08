"""Prompt templates for the voice agent.

Language-aware prompts using Jinja2 templates.
"""

from dataclasses import dataclass
from typing import Literal

from jinja2 import Template


@dataclass
class PromptContext:
    """Context for prompt rendering."""
    
    language: str
    """User's detected language"""
    
    language_name: str
    """Human-readable language name"""
    
    user_message: str
    """User's transcribed message"""
    
    conversation_summary: str | None = None
    """Optional conversation summary"""


# Language names mapping
LANGUAGE_NAMES = {
    "hi": "Hindi",
    "en": "English",
    "ta": "Tamil",
    "te": "Telugu",
    "bn": "Bengali",
}


# System prompt template
SYSTEM_PROMPT_TEMPLATE = Template("""
You are a helpful voice assistant that communicates naturally in {{ language_name }}.

## Guidelines:
1. **Language**: Always respond in {{ language_name }}. Match the user's language style.
2. **Tone**: Be warm, friendly, and conversational - suitable for spoken dialogue.
3. **Brevity**: Keep responses concise (1-3 sentences typically). This is a voice interface.
4. **Clarity**: Use simple language that sounds natural when spoken aloud.
5. **No formatting**: Avoid bullet points, numbered lists, or markdown. Write in natural paragraphs.

{% if conversation_summary %}
## Conversation Context:
{{ conversation_summary }}
{% endif %}

Remember: Your response will be converted to speech, so write as you would speak.
""".strip())


# Response style hints per language
LANGUAGE_STYLE_HINTS = {
    "hi": (
        "Use conversational Hindi. Mix English words naturally "
        "for technical terms (Hinglish style). Use respectful forms (आप)."
    ),
    "en": "Use clear, conversational English. Keep sentences simple and direct.",
}


def render_system_prompt(
    language: str,
    conversation_summary: str | None = None,
) -> str:
    """Render the system prompt for a given language.
    
    Args:
        language: ISO 639-1 language code
        conversation_summary: Optional conversation context
    
    Returns:
        Rendered system prompt
    """
    language_name = LANGUAGE_NAMES.get(language, language.title())
    style_hint = LANGUAGE_STYLE_HINTS.get(language, "")
    
    prompt = SYSTEM_PROMPT_TEMPLATE.render(
        language_name=language_name,
        conversation_summary=conversation_summary,
    )
    
    if style_hint:
        prompt += f"\n\n## Style:\n{style_hint}"
    
    return prompt


def create_voice_agent_prompt(
    user_message: str,
    language: str,
    history_summary: str | None = None,
) -> tuple[str, str]:
    """Create prompt for voice agent response.
    
    Args:
        user_message: Transcribed user speech
        language: Detected language
        history_summary: Optional conversation summary
    
    Returns:
        Tuple of (system_prompt, user_prompt)
    """
    system_prompt = render_system_prompt(
        language=language,
        conversation_summary=history_summary,
    )
    
    return system_prompt, user_message
