from __future__ import annotations

from pathlib import Path

from src.config import Settings


def test_settings_from_env_file(tmp_path) -> None:
    env_file = tmp_path / ".env.test"
    env_file.write_text(
        "\n".join(
            [
                "APP_ENV=testing",
                "DATABASE_URL=sqlite:///./tmp.db",
                "GEMINI_API_KEY=abc123",
                "GEMINI_MODEL=gemini-test",
                "QUERY_TIMEOUT_SECONDS=9",
                "RESULT_ROW_LIMIT=123",
                "CACHE_TTL_SECONDS=45",
                "LOG_LEVEL=DEBUG",
                "HISTORY_FILE=./history/test.json",
            ]
        ),
        encoding="utf-8",
    )

    settings = Settings.from_env(str(env_file))

    assert settings.app_env == "testing"
    assert settings.database_url.endswith("tmp.db")
    assert settings.gemini_api_key == "abc123"
    assert settings.gemini_model == "gemini-test"
    assert settings.query_timeout_seconds == 9
    assert settings.result_row_limit == 123
    assert settings.cache_ttl_seconds == 45
    assert settings.log_level == "DEBUG"
    assert settings.history_file == Path("./history/test.json")


def test_settings_defaults(monkeypatch) -> None:
    for key in [
        "APP_ENV",
        "DATABASE_URL",
        "GEMINI_API_KEY",
        "GEMINI_MODEL",
        "QUERY_TIMEOUT_SECONDS",
        "RESULT_ROW_LIMIT",
        "CACHE_TTL_SECONDS",
        "LOG_LEVEL",
        "HISTORY_FILE",
    ]:
        monkeypatch.delenv(key, raising=False)

    settings = Settings.from_env()

    assert settings.app_env == "development"
    assert settings.database_url == "sqlite:///./text2sql.db"
    assert settings.gemini_api_key is None
    assert settings.query_timeout_seconds == 5
    assert settings.result_row_limit == 1000
    assert settings.cache_ttl_seconds == 300
    assert settings.log_level == "INFO"
