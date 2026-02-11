"""Database connection, schema introspection, and query execution logic."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import sqlparse
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


class DatabaseError(RuntimeError):
    """Raised when a database operation fails."""


@dataclass(frozen=True, slots=True)
class QueryExecutionResult:
    sql: str
    rows: list[dict[str, Any]]
    row_count: int
    elapsed_ms: float


class DatabaseManager:
    """Database helper for running SQL safely in read-only flows."""

    def __init__(self, database_url: str) -> None:
        connect_args: dict[str, Any] = {}
        if database_url.startswith("sqlite"):
            connect_args["check_same_thread"] = False

        self.engine: Engine = create_engine(
            database_url,
            future=True,
            pool_pre_ping=True,
            connect_args=connect_args,
        )

    @property
    def dialect(self) -> str:
        return self.engine.dialect.name

    def close(self) -> None:
        self.engine.dispose()

    def test_connection(self) -> bool:
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except SQLAlchemyError:
            return False

    def execute_query(self, sql: str, timeout_seconds: int = 5, max_rows: int = 1000) -> QueryExecutionResult:
        started = time.perf_counter()

        try:
            with self.engine.connect() as conn:
                with conn.begin():
                    if self.dialect == "postgresql":
                        conn.execute(
                            text("SET LOCAL statement_timeout = :timeout_ms"),
                            {"timeout_ms": int(timeout_seconds * 1000)},
                        )

                    result = conn.execute(text(sql))
                    rows: list[dict[str, Any]] = []

                    if result.returns_rows:
                        fetched = result.fetchmany(max_rows + 1)
                        rows = [dict(row._mapping) for row in fetched[:max_rows]]

                    elapsed_ms = (time.perf_counter() - started) * 1000
                    return QueryExecutionResult(
                        sql=sql,
                        rows=rows,
                        row_count=len(rows),
                        elapsed_ms=round(elapsed_ms, 3),
                    )
        except SQLAlchemyError as exc:
            logger.exception("Database query failed")
            raise DatabaseError("Query execution failed") from exc

    def execute_script(self, script_path: str | Path) -> None:
        script_content = Path(script_path).read_text(encoding="utf-8")

        with self.engine.begin() as conn:
            if self.dialect == "sqlite":
                raw = conn.connection
                raw.executescript(script_content)
                return

            for statement in sqlparse.split(script_content):
                stripped = statement.strip()
                if stripped:
                    conn.exec_driver_sql(stripped)

    def get_schema_context(self) -> str:
        if self.dialect == "sqlite":
            return self._sqlite_schema_context()
        return self._postgres_schema_context()

    def _sqlite_schema_context(self) -> str:
        with self.engine.connect() as conn:
            tables = conn.execute(
                text(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
                )
            ).fetchall()

            sections: list[str] = []
            for (table_name,) in tables:
                columns = conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
                column_defs = ", ".join(f"{col[1]} {col[2]}" for col in columns)
                sections.append(f"{table_name}({column_defs})")
            return "\n".join(sections)

    def _postgres_schema_context(self) -> str:
        query = text(
            """
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position
            """
        )

        with self.engine.connect() as conn:
            rows = conn.execute(query).fetchall()

        grouped: dict[str, list[str]] = {}
        for table_name, column_name, data_type in rows:
            grouped.setdefault(table_name, []).append(f"{column_name} {data_type}")

        return "\n".join(f"{table}({', '.join(cols)})" for table, cols in grouped.items())
