from __future__ import annotations

import os
from functools import lru_cache
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with secure defaults and environment overrides."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    APP_NAME: str = "The Royal Banquet Palace"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="development")
    DEBUG: bool = True

    HOST: str = "0.0.0.0"
    PORT: int = 8000

    DATABASE_URL: str = Field(default="sqlite+aiosqlite:///./royal_banquet.db")
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ACCOUNT_LOCKOUT_THRESHOLD: int = 5
    ACCOUNT_LOCKOUT_SECONDS: int = 300

    DEFAULT_ADMIN_USERNAME: str = "admin@theroyalbanquetpalace.com"
    DEFAULT_ADMIN_PASSWORD: str = "RoyalDwarka2026!"

    CORS_ORIGINS: List[str] = [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://theroyalbanquetpalace.com",
        "https://www.theroyalbanquetpalace.com",
    ]

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production" and not self.DEBUG


@lru_cache()
def get_settings() -> Settings:
    """Returns singleton cached settings instance."""
    return Settings()
