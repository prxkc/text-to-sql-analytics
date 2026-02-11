"""Application entrypoint."""

from __future__ import annotations

import uvicorn

from src.api import create_app
from src.config import Settings
from src.database import DatabaseManager
from src.query_validator import QueryValidator
from src.text2sql_engine import GeminiProvider, RuleBasedProvider, Text2SQLEngine
from src.utils import configure_logging


def build_engine(settings: Settings) -> Text2SQLEngine:
    database = DatabaseManager(settings.database_url)

    if settings.gemini_api_key:
        provider = GeminiProvider(settings.gemini_api_key, settings.gemini_model)
    else:
        provider = RuleBasedProvider(
            {
                "how many products are currently not discontinued": (
                    "SELECT COUNT(*) AS not_discontinued_products "
                    "FROM products WHERE discontinued = 0"
                )
            }
        )

    validator = QueryValidator(max_rows=settings.result_row_limit)
    return Text2SQLEngine(
        database=database,
        llm_provider=provider,
        validator=validator,
        timeout_seconds=settings.query_timeout_seconds,
        result_row_limit=settings.result_row_limit,
        cache_ttl_seconds=settings.cache_ttl_seconds,
        history_file=settings.history_file,
    )


def main() -> None:
    settings = Settings.from_env()
    configure_logging(settings.log_level)

    app = create_app(build_engine(settings))
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
