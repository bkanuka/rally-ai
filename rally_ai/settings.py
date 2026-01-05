"""
Application settings loaded via pydantic-settings.

This module centralizes configuration and supports loading from environment
variables and a local .env file in the project root.

Environment variables (with prefix `RALLY_` by default):
- RALLY_GOOGLE_API_KEY (or fallback: GOOGLE_API_KEY)
- RALLY_MODEL (optional, default: "gemini-2.5-flash")

Usage:
    from rally_ai.settings import settings
    print(settings.model)
    print(settings.google_api_key)
"""
from __future__ import annotations

from functools import lru_cache

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the application."""

    # Prefer the app-prefixed secret but allow GOOGLE_API_KEY as a fallback for convenience
    google_api_key: str = Field(
        ...,
        validation_alias=AliasChoices("RALLY_GOOGLE_API_KEY", "GOOGLE_API_KEY"),
        description="Google API key used by pydantic-ai's Google provider",
    )

    # Default model can be overridden via env var RALLY_MODEL
    model: str = Field(
        default="gemini-2.5-flash",
        validation_alias=AliasChoices("RALLY_MODEL", "MODEL"),
        description="Default LLM model identifier",
    )

    # Rally Username and Password secrets
    rally_username: str = Field(
        ...,
        description="Rally username for authentication",
    )
    rally_password: str = Field(
        ...,
        description="Rally password for authentication",
    )

    # Facebook username and password secrets
    fb_email: str = Field(
        ...,
        description="Facebook username for authentication",
    )
    fb_password: str = Field(
        ...,
        description="Facebook password for authentication",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache settings; raises ValueError if required values are missing."""
    settings = Settings()
    return settings


settings = get_settings()
