"""Language detection from Whisper ASR output."""

from dataclasses import dataclass

from loguru import logger


@dataclass
class LanguageDetectionResult:
    """Language detection result."""
    
    language: str
    """ISO 639-1 language code"""
    
    confidence: float
    """Detection confidence (0.0-1.0)"""
    
    language_name: str
    """Human-readable language name"""


# Language code mapping
LANGUAGE_CODES = {
    "hi": "Hindi",
    "en": "English",
    "ta": "Tamil",
    "te": "Telugu",
    "bn": "Bengali",
    "mr": "Marathi",
    "gu": "Gujarati",
    "kn": "Kannada",
    "ml": "Malayalam",
    "pa": "Punjabi",
    "or": "Odia",
    "as": "Assamese",
}

# Default fallback
DEFAULT_LANGUAGE = "hi"


def detect_language_from_tokens(
    token_ids: list[int],
    tokenizer,
    supported_languages: list[str] | None = None,
) -> LanguageDetectionResult:
    """Detect language from Whisper token sequence.
    
    Args:
        token_ids: Generated token IDs from Whisper
        tokenizer: Whisper tokenizer
        supported_languages: List of supported language codes
    
    Returns:
        Language detection result
    """
    supported = supported_languages or list(LANGUAGE_CODES.keys())
    
    # Whisper uses special tokens for language
    # Format: <|language|>
    try:
        for i, token_id in enumerate(token_ids[:5]):
            token = tokenizer.decode([token_id])
            if token.startswith("<|") and token.endswith("|>"):
                lang_code = token[2:-2]
                if lang_code in LANGUAGE_CODES:
                    if lang_code in supported:
                        return LanguageDetectionResult(
                            language=lang_code,
                            confidence=0.9,
                            language_name=LANGUAGE_CODES[lang_code],
                        )
                    else:
                        logger.warning(f"Detected {lang_code} but not in supported languages")
    except Exception as e:
        logger.error(f"Language detection failed: {e}")
    
    # Fallback
    return LanguageDetectionResult(
        language=DEFAULT_LANGUAGE,
        confidence=0.5,
        language_name=LANGUAGE_CODES.get(DEFAULT_LANGUAGE, "Unknown"),
    )


def detect_language_from_text(
    text: str,
    supported_languages: list[str] | None = None,
) -> LanguageDetectionResult:
    """Detect language from transcribed text using heuristics.
    
    Args:
        text: Transcribed text
        supported_languages: List of supported language codes
    
    Returns:
        Language detection result
    """
    supported = supported_languages or list(LANGUAGE_CODES.keys())
    
    # Simple heuristic: check for Devanagari script
    devanagari_chars = sum(1 for c in text if '\u0900' <= c <= '\u097F')
    total_chars = len(text.replace(" ", ""))
    
    if total_chars == 0:
        return LanguageDetectionResult(
            language=DEFAULT_LANGUAGE,
            confidence=0.0,
            language_name=LANGUAGE_CODES.get(DEFAULT_LANGUAGE, "Unknown"),
        )
    
    devanagari_ratio = devanagari_chars / total_chars
    
    if devanagari_ratio > 0.5 and "hi" in supported:
        return LanguageDetectionResult(
            language="hi",
            confidence=min(0.9, devanagari_ratio),
            language_name="Hindi",
        )
    elif devanagari_ratio < 0.1 and "en" in supported:
        return LanguageDetectionResult(
            language="en",
            confidence=min(0.9, 1 - devanagari_ratio),
            language_name="English",
        )
    else:
        # Likely code-switched (Hinglish)
        return LanguageDetectionResult(
            language="hi",  # Default to Hindi for Hinglish
            confidence=0.7,
            language_name="Hindi",
        )
