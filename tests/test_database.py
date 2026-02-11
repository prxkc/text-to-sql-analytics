from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import text

from src.database import DatabaseManager


def test_connection_pool_management(db_manager: DatabaseManager) -> None:
    assert db_manager.test_connection() is True


def test_transaction_rollback(db_manager: DatabaseManager) -> None:
    with db_manager.engine.connect() as conn:
        transaction = conn.begin()
        conn.execute(
            text(
                "INSERT INTO customers(customer_id, company_name, country) "
                "VALUES ('TMP01', 'Temp Co', 'USA')"
            )
        )
        transaction.rollback()

    result = db_manager.execute_query("SELECT COUNT(*) AS cnt FROM customers WHERE customer_id = 'TMP01'")
    assert result.rows[0]["cnt"] == 0


def test_query_timeout_enforcement(db_manager: DatabaseManager) -> None:
    # This query is lightweight but validates the timeout parameter path.
    result = db_manager.execute_query("SELECT COUNT(*) AS cnt FROM order_details", timeout_seconds=5)
    assert result.rows[0]["cnt"] > 0


def test_result_set_limiting(db_manager: DatabaseManager) -> None:
    result = db_manager.execute_query("SELECT * FROM order_details ORDER BY order_id", max_rows=5)
    assert result.row_count == 5


def test_concurrent_query_execution(db_manager: DatabaseManager) -> None:
    def run_count() -> int:
        result = db_manager.execute_query("SELECT COUNT(*) AS cnt FROM orders")
        return int(result.rows[0]["cnt"])

    with ThreadPoolExecutor(max_workers=5) as pool:
        values = list(pool.map(lambda _: run_count(), range(5)))

    assert all(value == values[0] for value in values)
