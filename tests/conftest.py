from __future__ import annotations

from pathlib import Path

import pytest

from src.accuracy_cases import RULE_BASED_SQL_MAP
from src.database import DatabaseManager
from src.query_validator import QueryValidator
from src.text2sql_engine import RuleBasedProvider, Text2SQLEngine


@pytest.fixture()
def sqlite_db_url(tmp_path) -> str:
    return f"sqlite:///{tmp_path / 'test_text2sql.db'}"


@pytest.fixture()
def db_manager(sqlite_db_url: str) -> DatabaseManager:
    db = DatabaseManager(sqlite_db_url)

    project_root = Path(__file__).resolve().parents[1]
    db.execute_script(project_root / "data" / "schema" / "schema_sqlite.sql")
    db.execute_script(project_root / "data" / "schema" / "seed.sql")

    yield db

    db.close()


@pytest.fixture()
def query_validator() -> QueryValidator:
    return QueryValidator(max_rows=1000)


@pytest.fixture()
def text2sql_engine(db_manager: DatabaseManager, query_validator: QueryValidator) -> Text2SQLEngine:
    return Text2SQLEngine(
        database=db_manager,
        llm_provider=RuleBasedProvider(RULE_BASED_SQL_MAP),
        validator=query_validator,
        timeout_seconds=5,
        result_row_limit=1000,
        cache_ttl_seconds=300,
    )
