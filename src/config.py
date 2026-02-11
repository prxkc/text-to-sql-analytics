"""Configuration management for the Text2SQL analytics system."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass(frozen=True, slots=True)
class Settings:
    app_env: str
    database_url: str
    gemini_api_key: Optional[str]
    gemini_model: str
    query_timeout_seconds: int
    result_row_limit: int
    cache_ttl_seconds: int
    log_level: str
    history_file: Path

    @classmethod
    def from_env(cls, env_file: str | None = None) -> "Settings":
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()

        return cls(
            app_env=os.getenv("APP_ENV", "development"),
            database_url=os.getenv("DATABASE_URL", "sqlite:///./text2sql.db"),
            gemini_api_key=os.getenv("GEMINI_API_KEY"),
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
            query_timeout_seconds=int(os.getenv("QUERY_TIMEOUT_SECONDS", "5")),
            result_row_limit=int(os.getenv("RESULT_ROW_LIMIT", "1000")),
            cache_ttl_seconds=int(os.getenv("CACHE_TTL_SECONDS", "300")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            history_file=Path(os.getenv("HISTORY_FILE", "./query_history.json")),
        )
