from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# config.py -> app/ -> project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """Application settings loaded from env / project-root .env."""

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE) if ENV_FILE.exists() else None,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- PostgreSQL ---
    pg_host: str = Field(default="127.0.0.1", alias="PG_HOST")
    pg_port: int = Field(default=5432, alias="PG_PORT")
    pg_user: str = Field(default="db_owner", alias="PG_USER")
    pg_password: str = Field(default="", alias="PG_PASSWORD")
    pg_database: str = Field(default="evolve", alias="PG_DATABASE")
    pool_size: int = Field(default=5, alias="PG_POOL_SIZE")
    max_overflow: int = Field(default=5, alias="PG_MAX_OVERFLOW")
    pool_timeout: int = Field(default=30, alias="PG_POOL_TIMEOUT")
    pool_recycle: int = Field(default=3600, alias="PG_POOL_RECYCLE")
    echo_sql: bool = Field(default=False, alias="PG_ECHO")

    # --- LLM ---
    llm_base_url: str = Field(
        default="http://192.168.0.172:10065/v1",
        alias="LLM_BASE_URL",
    )
    llm_api_key: str = Field(default="openai", alias="LLM_API_KEY")
    llm_model: str = Field(default="qwen", alias="LLM_USE_MODEL")
    llm_temperature: float = Field(default=0.0, alias="LLM_TEMPERATURE")
    llm_timeout: int = Field(default=120, alias="LLM_TIMEOUT")

    # --- Embedding ---
    embedding_dim: int = Field(default=1536, alias="EMBEDDING_DIM")
    embedding_model: str = Field(
        default="text-embedding-3-small",
        alias="EMBEDDING_MODEL",
    )

    # --- App ---
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    default_decay_half_life_days: float = 30.0

    @property
    def database_url(self) -> str:
        user = quote_plus(self.pg_user)
        password = quote_plus(self.pg_password)
        return (
            f"postgresql+asyncpg://{user}:{password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_database}"
        )

    @property
    def database_url_sync(self) -> str:
        user = quote_plus(self.pg_user)
        password = quote_plus(self.pg_password)
        return (
            f"postgresql://{user}:{password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_database}"
        )

    @field_validator("llm_temperature", mode="before")
    @classmethod
    def _coerce_temp(cls, v: Any) -> float:
        return float(v) if v is not None else 0.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
