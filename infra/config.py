from functools import lru_cache
import json
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

SUPPORTED_NOTIFICATION_CHANNELS = {"console", "slack", "email"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_name: str = "JobRadar"
    app_version: str = "0.1.0"
    debug: bool = False
    operational_mode: Literal["demo", "local-dev", "future-hosted"] = "local-dev"

    # Database
    database_url: str = "postgresql://jobradar:jobradar@localhost:5432/jobradar"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Security (placeholder)
    secret_key: str = "change-me-in-production"

    # Ownership / user-scope (readiness, not auth)
    default_user_id: str = "default"
    enable_user_scope_header: bool = True

    # Feature flags (operational boundary)
    enable_export_api: bool = True
    export_archive_dir: str = "exports/archive"

    # LLM (placeholder for future use)
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # Notification channels (lightweight provider boundary)
    enabled_notification_channels: list[str] = Field(default_factory=lambda: ["console"])
    enable_notification_console_fallback: bool = True
    slack_webhook_url: str = ""
    email_smtp_host: str = ""

    @field_validator("default_user_id")
    @classmethod
    def _validate_default_user_id(cls, value: str) -> str:
        normalized = (value or "").strip()
        return normalized or "default"

    @field_validator("enabled_notification_channels", mode="before")
    @classmethod
    def _parse_channels(cls, value):
        if value is None:
            return ["console"]
        if isinstance(value, str):
            # Supports both JSON-style and comma-separated env values.
            normalized = value.strip()
            if normalized.startswith("["):
                try:
                    parsed = json.loads(normalized)
                    if isinstance(parsed, list):
                        return parsed
                except json.JSONDecodeError:
                    pass
            return [part.strip() for part in normalized.split(",") if part.strip()]
        return value

    @field_validator("enabled_notification_channels")
    @classmethod
    def _validate_channels(cls, value: list[str]) -> list[str]:
        deduped: list[str] = []
        seen: set[str] = set()
        for channel in value:
            normalized = str(channel).strip().lower()
            if not normalized or normalized in seen or normalized not in SUPPORTED_NOTIFICATION_CHANNELS:
                continue
            deduped.append(normalized)
            seen.add(normalized)
        return deduped or ["console"]

    @property
    def effective_notification_channels(self) -> list[str]:
        channels = list(self.enabled_notification_channels or ["console"])
        if self.enable_notification_console_fallback and "console" not in channels:
            channels.insert(0, "console")
        return channels


@lru_cache
def get_settings() -> Settings:
    return Settings()
