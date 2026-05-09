"""Application settings loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All runtime configuration.

    Values are read (in priority order) from: environment → .env file → defaults.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ---- App ----
    app_env: Literal["development", "test", "production"] = "development"
    app_secret_key: str = Field(
        default="dev-secret-please-change-me-in-production-32b",
        min_length=32,
    )
    cors_origins: str = "http://localhost:3000"

    # ---- LLM ----
    anthropic_api_key: str = "sk-ant-placeholder"
    model_reasoning: str = "claude-opus-4-20250514"
    model_generation: str = "claude-sonnet-4-20250514"
    model_fast: str = "claude-haiku-4-20250514"

    # ---- Tools ----
    tavily_api_key: str = ""
    enable_web_search: bool = True
    enable_rag: bool = True
    enable_byok: bool = True

    # ---- Observability ----
    langsmith_tracing: bool = False
    langsmith_api_key: str = ""
    langsmith_project: str = "planmate-ai"

    # ---- Database ----
    database_url: str = "postgresql+asyncpg://planmate:planmate@localhost:5432/planmate"

    # ---- Supabase (optional, for production auth) ----
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""

    # ---- Derived helpers ----

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_test(self) -> bool:
        return self.app_env == "test"


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor — use as FastAPI dependency."""
    return Settings()
