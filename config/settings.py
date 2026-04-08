"""Application settings with validation and environment loading."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ASRSettings(BaseSettings):
    """ASR model configuration."""
    model_path: Path = Field(default=Path("models/asr/whisper-vaani"))
    model_name: str = Field(default="openai/whisper-small")
    use_onnx: bool = Field(default=True)
    device: str = Field(default="cpu")


class VADSettings(BaseSettings):
    """Voice Activity Detection configuration."""
    threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    silence_duration_ms: int = Field(default=600, ge=100, le=2000)
    sample_rate: int = Field(default=16000)
    chunk_size_ms: int = Field(default=30)


class TTSSettings(BaseSettings):
    """TTS model configuration."""
    model_path: Path = Field(default=Path("models/tts/xtts"))
    model_name: str = Field(default="tts_models/multilingual/multi-dataset/xtts_v2")
    device: str = Field(default="cpu")
    speaker_wav: Path | None = Field(default=None)


class LLMSettings(BaseSettings):
    """Gemini LLM configuration."""
    api_key: str = Field(default="")
    model_name: str = Field(default="gemini-1.5-pro")
    max_tokens: int = Field(default=1024)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    timeout_seconds: int = Field(default=30)


class ServerSettings(BaseSettings):
    """Server configuration."""
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000, ge=1, le=65535)
    debug: bool = Field(default=False)
    max_connections: int = Field(default=100)
    cors_origins: list[str] = Field(default=["*"])


class Settings(BaseSettings):
    """Main application settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )
    
    # Sub-settings
    asr: ASRSettings = Field(default_factory=ASRSettings)
    vad: VADSettings = Field(default_factory=VADSettings)
    tts: TTSSettings = Field(default_factory=TTSSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    server: ServerSettings = Field(default_factory=ServerSettings)
    
    # General settings
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(default="INFO")
    supported_languages: list[str] = Field(default=["hi", "en"])
    data_dir: Path = Field(default=Path("data"))
    
    @field_validator("supported_languages", mode="before")
    @classmethod
    def parse_languages(cls, v):
        if isinstance(v, str):
            return [lang.strip() for lang in v.split(",")]
        return v


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
