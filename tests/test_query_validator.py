from __future__ import annotations

import pytest

from src.query_validator import QueryValidator, SQLValidationError


def test_block_insert_statements(query_validator: QueryValidator) -> None:
    with pytest.raises(SQLValidationError):
        query_validator.validate("INSERT INTO products(product_name) VALUES ('X')")


def test_block_drop_statements(query_validator: QueryValidator) -> None:
    with pytest.raises(SQLValidationError):
        query_validator.validate("DROP TABLE products")


def test_allow_select_statements(query_validator: QueryValidator) -> None:
    validated = query_validator.validate("SELECT product_id FROM products")

    assert "SELECT" in validated.sanitized_sql.upper()


def test_sql_injection_prevention(query_validator: QueryValidator) -> None:
    with pytest.raises(SQLValidationError):
        query_validator.validate("SELECT * FROM products; DROP TABLE products;")


def test_block_system_table_access(query_validator: QueryValidator) -> None:
    with pytest.raises(SQLValidationError):
        query_validator.validate("SELECT * FROM pg_catalog.pg_tables")


def test_result_row_limit_enforcement(query_validator: QueryValidator) -> None:
    validated = query_validator.validate("SELECT * FROM products LIMIT 5000")

    assert "LIMIT 1000" in validated.sanitized_sql
    assert validated.limit_applied is True


def test_add_limit_when_missing(query_validator: QueryValidator) -> None:
    validated = query_validator.validate("SELECT * FROM products")

    assert validated.limit_applied is True
    assert "LIMIT 1000" in validated.sanitized_sql


def test_block_invalid_syntax(query_validator: QueryValidator) -> None:
    with pytest.raises(SQLValidationError):
        query_validator.validate("SELECT FROM")


def test_block_forbidden_function(query_validator: QueryValidator) -> None:
    with pytest.raises(SQLValidationError):
        query_validator.validate("SELECT pg_sleep(1)")


def test_is_safe_select_helper(query_validator: QueryValidator) -> None:
    assert query_validator.is_safe_select("SELECT 1") is True
    assert query_validator.is_safe_select("DELETE FROM products") is False


def test_limit_expression_without_numeric_literal(query_validator: QueryValidator) -> None:
    validated = query_validator.validate("SELECT * FROM products LIMIT ALL")
    assert validated.limit_applied is True
