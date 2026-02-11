from __future__ import annotations

import pytest

from src.database import DatabaseManager
from src.query_validator import QueryValidator
from src.text2sql_engine import RuleBasedProvider, Text2SQLEngine, extract_sql_from_response


def test_end_to_end_simple_query(text2sql_engine: Text2SQLEngine) -> None:
    result = text2sql_engine.ask("How many products are currently not discontinued?")

    assert result.row_count == 1
    assert "product_count" in result.rows[0]


def test_multi_table_join_query(text2sql_engine: Text2SQLEngine) -> None:
    result = text2sql_engine.ask("What is the revenue contribution of each supplier?")

    assert result.row_count >= 1
    assert "supplier_id" in result.rows[0]


def test_aggregate_query_generation(text2sql_engine: Text2SQLEngine) -> None:
    result = text2sql_engine.ask("Show monthly sales trends for 1997")

    assert result.row_count >= 1
    assert "sales_month" in result.rows[0]


def test_error_recovery_mechanism(db_manager: DatabaseManager) -> None:
    engine = Text2SQLEngine(
        database=db_manager,
        llm_provider=RuleBasedProvider({}),
        validator=QueryValidator(max_rows=1000),
    )

    with pytest.raises(RuntimeError):
        engine.ask("unknown question")


def test_invalid_question_handling(text2sql_engine: Text2SQLEngine) -> None:
    with pytest.raises(ValueError):
        text2sql_engine.ask("   ")


def test_query_caching(text2sql_engine: Text2SQLEngine) -> None:
    first = text2sql_engine.ask("List all customers from Germany")
    second = text2sql_engine.ask("List all customers from Germany")

    assert first.cached is False
    assert second.cached is True


def test_extract_sql_from_code_fence() -> None:
    sql = extract_sql_from_response("```sql\nSELECT * FROM products\n```")
    assert sql == "SELECT * FROM products"
