"""SQL validation and sanitization utilities for secure query execution."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

import sqlglot
from sqlglot import exp


class SQLValidationError(ValueError):
    """Raised when SQL violates system restrictions."""


@dataclass(frozen=True, slots=True)
class ValidatedQuery:
    original_sql: str
    sanitized_sql: str
    limit_applied: bool


class QueryValidator:
    """Ensures that generated SQL is safe and constrained to read-only analytics."""

    BLOCKED_KEYWORDS = {
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "CREATE",
        "ALTER",
        "TRUNCATE",
        "GRANT",
        "REVOKE",
        "MERGE",
        "EXECUTE",
        "CALL",
        "DO",
        "COMMIT",
        "ROLLBACK",
        "BEGIN",
        "SET ROLE",
        "COPY",
    }
    BLOCKED_FUNCTIONS = {"pg_sleep", "dblink_connect", "pg_terminate_backend"}

    def __init__(self, max_rows: int = 1000, blocked_schemas: Iterable[str] | None = None) -> None:
        self.max_rows = max_rows
        self.blocked_schemas = set(blocked_schemas or {"pg_catalog", "information_schema"})

    def validate(self, sql: str) -> ValidatedQuery:
        if not sql or not sql.strip():
            raise SQLValidationError("Generated SQL is empty")

        cleaned = self._strip_comments(sql).strip().rstrip(";")
        if not re.match(r"(?is)^\s*(with|select)\b", cleaned):
            raise SQLValidationError("Only SELECT statements are allowed")

        if ";" in cleaned:
            raise SQLValidationError("Multiple statements are not allowed")

        self._check_blocked_keywords(cleaned)

        try:
            parsed = sqlglot.parse(cleaned, read="postgres")
        except sqlglot.errors.ParseError as exc:
            raise SQLValidationError(f"Invalid SQL syntax: {exc}") from exc

        if len(parsed) != 1:
            raise SQLValidationError("Only a single SQL statement is allowed")

        expression = parsed[0]
        self._check_forbidden_nodes(expression)
        self._check_system_table_access(expression)

        sanitized_sql, limit_applied = self._enforce_limit(cleaned, expression)
        return ValidatedQuery(original_sql=sql, sanitized_sql=sanitized_sql, limit_applied=limit_applied)

    def is_safe_select(self, sql: str) -> bool:
        try:
            self.validate(sql)
            return True
        except SQLValidationError:
            return False

    @staticmethod
    def _strip_comments(sql: str) -> str:
        sql = re.sub(r"--.*?$", "", sql, flags=re.MULTILINE)
        sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
        return sql

    def _check_blocked_keywords(self, sql: str) -> None:
        normalized = re.sub(r"'[^']*'", "", sql.upper())
        for keyword in self.BLOCKED_KEYWORDS:
            if re.search(rf"\b{re.escape(keyword)}\b", normalized):
                raise SQLValidationError(f"Blocked SQL keyword detected: {keyword}")

    def _check_forbidden_nodes(self, expression: exp.Expression) -> None:
        forbidden_node_types: tuple[type[exp.Expression], ...] = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Create,
            exp.Drop,
            exp.Alter,
            exp.Command,
            exp.Transaction,
        )

        for node in expression.walk():
            if isinstance(node, forbidden_node_types):
                raise SQLValidationError(f"Blocked SQL operation: {node.key}")

            if isinstance(node, exp.Anonymous) and node.name.lower() in self.BLOCKED_FUNCTIONS:
                raise SQLValidationError(f"Blocked SQL function: {node.name}")

    def _check_system_table_access(self, expression: exp.Expression) -> None:
        for table in expression.find_all(exp.Table):
            table_name = table.name.lower()
            schema_name = (table.db or "").lower()

            if schema_name in self.blocked_schemas:
                raise SQLValidationError(f"System schema access is blocked: {schema_name}.{table_name}")
            if table_name.startswith("pg_"):
                raise SQLValidationError(f"System table access is blocked: {table_name}")

    def _enforce_limit(self, original_sql: str, expression: exp.Expression) -> tuple[str, bool]:
        rendered = original_sql.strip()
        limit_applied = False

        existing_limit = self._extract_numeric_limit(expression)
        if existing_limit is None:
            limit_applied = True
            return f"SELECT * FROM ({rendered}) AS guarded_query LIMIT {self.max_rows}", limit_applied

        if existing_limit > self.max_rows:
            limit_applied = True
            return f"SELECT * FROM ({rendered}) AS guarded_query LIMIT {self.max_rows}", limit_applied

        return rendered, limit_applied

    @staticmethod
    def _extract_numeric_limit(expression: exp.Expression) -> int | None:
        limit_expression = expression.args.get("limit")
        if not limit_expression:
            return None

        limit_value_expr = limit_expression.args.get("expression")
        if isinstance(limit_value_expr, exp.Literal) and limit_value_expr.is_int:
            return int(limit_value_expr.this)

        return None
