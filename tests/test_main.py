from __future__ import annotations

import runpy
from pathlib import Path

from src.config import Settings
from src.main import build_engine, main
from src.text2sql_engine import RuleBasedProvider


def _settings(tmp_path, gemini_api_key=None) -> Settings:
    return Settings(
        app_env="testing",
        database_url="sqlite:///./test_main.db",
        gemini_api_key=gemini_api_key,
        gemini_model="gemini-test",
        query_timeout_seconds=5,
        result_row_limit=1000,
        cache_ttl_seconds=60,
        log_level="INFO",
        history_file=tmp_path / "history.json",
    )


def test_build_engine_uses_rule_provider_when_no_api_key(tmp_path) -> None:
    engine = build_engine(_settings(tmp_path, gemini_api_key=None))

    assert isinstance(engine.llm_provider, RuleBasedProvider)


def test_build_engine_uses_gemini_provider_when_api_key(monkeypatch, tmp_path) -> None:
    class DummyGeminiProvider:
        def __init__(self, api_key: str, model_name: str) -> None:
            self.api_key = api_key
            self.model_name = model_name

        def generate_sql(self, question: str, schema_context: str) -> str:
            return "SELECT 1"

    monkeypatch.setattr("src.main.GeminiProvider", DummyGeminiProvider)

    engine = build_engine(_settings(tmp_path, gemini_api_key="secret"))

    assert engine.llm_provider.api_key == "secret"
    assert engine.llm_provider.model_name == "gemini-test"


def test_main_invokes_uvicorn(monkeypatch, tmp_path) -> None:
    settings = _settings(tmp_path, gemini_api_key=None)
    called = {"uvicorn": False}

    monkeypatch.setattr("src.main.Settings.from_env", lambda: settings)
    monkeypatch.setattr("src.main.create_app", lambda engine: object())

    def fake_uvicorn_run(app, host: str, port: int) -> None:
        called["uvicorn"] = True
        assert host == "0.0.0.0"
        assert port == 8000

    monkeypatch.setattr("src.main.uvicorn.run", fake_uvicorn_run)

    main()

    assert called["uvicorn"] is True


def test_module_main_executes_main(monkeypatch) -> None:
    called = {"main": False}

    monkeypatch.setattr("src.main.main", lambda: called.__setitem__("main", True))
    runpy.run_module("src.__main__", run_name="__main__")

    assert called["main"] is True
