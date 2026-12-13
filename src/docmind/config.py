from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
AppEnv = Literal["development", "staging", "production"]


class Settings(BaseSettings):
    """
    Configuration settings for the application.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="DOCMIND_",
        extra="ignore",
    )

    app_env: AppEnv = "development"
    app_name: str = "DocMind"
    log_level: LogLevel = "INFO"

    data_dir: Path = Path("data")

    allowed_extensions: frozenset[str] = frozenset([".txt", ".md"])
    max_file_size: int = Field(default=10, gt=0, le=100)

    @field_validator("data_dir")
    @classmethod
    def _resolve_data_dir(cls, value: Path) -> Path:
        """Turn a relative path into an absolute one so it doesn't depend on later cwd changes."""
        return value.expanduser().resolve()

    @field_validator("allowed_extensions")
    @classmethod
    def _normalize_extensions(cls, value: frozenset[str]) -> frozenset[str]:
        """Accept 'MD', 'md' or '.md' and store all of them as '.md'."""
        return frozenset(
            ext.lower() if ext.startswith(".") else f".{ext.lower()}" for ext in value
        )

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
