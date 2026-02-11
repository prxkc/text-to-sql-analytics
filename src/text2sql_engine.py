"""Text2SQL pipeline orchestration."""

from __future__ import annotations

import json
import logging
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Protocol

from cachetools import TTLCache
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from src.database import DatabaseError, DatabaseManager
from src.query_validator import QueryValidator, SQLValidationError

logger = logging.getLogger(__name__)


class LLMProvider(Protocol):
    def generate_sql(self, question: str, schema_context: str) -> str:
        """Generate SQL for a natural language question."""


@dataclass(frozen=True, slots=True)
class QueryHistoryEntry:
    question: str
    sql: str
    elapsed_ms: float
    success: bool
    error: str | None
    created_at: float


@dataclass(frozen=True, slots=True)
class QueryResult:
    question: str
    sql: str
    rows: list[dict[str, Any]]
    row_count: int
    elapsed_ms: float
    cached: bool = False


class GeminiProvider:
    """Gemini-backed SQL generator with retry logic."""

    def __init__(self, api_key: str, model_name: str = "gemini-1.5-flash") -> None:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    @retry(
        retry=retry_if_exception_type(RuntimeError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        reraise=True,
    )
    def generate_sql(self, question: str, schema_context: str) -> str:
        prompt = self._build_prompt(question=question, schema_context=schema_context)
        response = self.model.generate_content(prompt)
        text_output = (response.text or "").strip()

        if not text_output:
            raise RuntimeError("Gemini returned an empty response")

        return extract_sql_from_response(text_output)

    @staticmethod
    def _build_prompt(question: str, schema_context: str) -> str:
        return (
            "You are a PostgreSQL Text2SQL assistant. Generate exactly one safe SELECT query.\n"
            "Rules:\n"
            "- Return SQL only, no markdown or explanation.\n"
            "- Allowed: SELECT, JOIN, GROUP BY, HAVING, CTEs, subqueries.\n"
            "- Forbidden: INSERT, UPDATE, DELETE, DROP, CREATE, ALTER, GRANT, transaction commands.\n"
            "- Never query pg_catalog or information_schema.\n"
            "Schema:\n"
            f"{schema_context}\n"
            "Question:\n"
            f"{question}\n"
        )


class RuleBasedProvider:
    """Deterministic provider for tests and offline demonstrations."""

    def __init__(self, mapping: dict[str, str]) -> None:
        self.mapping = {self._normalize(k): v for k, v in mapping.items()}

    def generate_sql(self, question: str, schema_context: str) -> str:
        normalized_question = self._normalize(question)
        if normalized_question not in self.mapping:
            raise RuntimeError(f"No SQL mapping found for question: {question}")
        return self.mapping[normalized_question]

    @staticmethod
    def _normalize(value: str) -> str:
        return " ".join(value.strip().lower().split())


class Text2SQLEngine:
    """Converts natural language analytics questions into validated SQL execution."""

    def __init__(
        self,
        database: DatabaseManager,
        llm_provider: LLMProvider,
        validator: QueryValidator | None = None,
        timeout_seconds: int = 5,
        result_row_limit: int = 1000,
        cache_ttl_seconds: int = 300,
        history_file: str | Path | None = None,
    ) -> None:
        self.database = database
        self.llm_provider = llm_provider
        self.validator = validator or QueryValidator(max_rows=result_row_limit)
        self.timeout_seconds = timeout_seconds
        self.result_row_limit = result_row_limit
        self.cache: TTLCache[str, QueryResult] = TTLCache(maxsize=256, ttl=cache_ttl_seconds)
        self.history_file = Path(history_file) if history_file else None
        self.history: list[QueryHistoryEntry] = []

    def ask(self, question: str) -> QueryResult:
        normalized_question = self._normalize_question(question)
        if not normalized_question:
            raise ValueError("Question must not be empty")

        cached_result = self.cache.get(normalized_question)
        if cached_result:
            return QueryResult(
                question=cached_result.question,
                sql=cached_result.sql,
                rows=cached_result.rows,
                row_count=cached_result.row_count,
                elapsed_ms=cached_result.elapsed_ms,
                cached=True,
            )

        start = time.perf_counter()
        schema_context = self.database.get_schema_context()

        try:
            raw_sql = self.llm_provider.generate_sql(normalized_question, schema_context)
            validated = self.validator.validate(raw_sql)
            executed = self.database.execute_query(
                validated.sanitized_sql,
                timeout_seconds=self.timeout_seconds,
                max_rows=self.result_row_limit,
            )
            elapsed_ms = (time.perf_counter() - start) * 1000

            result = QueryResult(
                question=question,
                sql=validated.sanitized_sql,
                rows=executed.rows,
                row_count=executed.row_count,
                elapsed_ms=round(elapsed_ms, 3),
                cached=False,
            )
            self.cache[normalized_question] = result
            self._append_history(question=question, sql=validated.sanitized_sql, elapsed_ms=result.elapsed_ms)
            return result

        except (RuntimeError, SQLValidationError, DatabaseError) as exc:
            elapsed_ms = (time.perf_counter() - start) * 1000
            self._append_history(
                question=question,
                sql="",
                elapsed_ms=round(elapsed_ms, 3),
                success=False,
                error="Unable to generate a safe query",
            )
            logger.exception("Text2SQL query failed")
            raise RuntimeError("Unable to generate a safe query") from exc

    def get_history(self) -> list[QueryHistoryEntry]:
        return list(self.history)

    def evaluate_accuracy(self, question: str, expected_sql: str) -> dict[str, Any]:
        generated = self.ask(question)

        expected_validated = self.validator.validate(expected_sql)
        expected = self.database.execute_query(
            expected_validated.sanitized_sql,
            timeout_seconds=self.timeout_seconds,
            max_rows=self.result_row_limit,
        )

        execution_success = 1
        result_match = int(generated.rows == expected.rows)
        quality_metrics = self._query_quality_metrics(generated.sql, generated.elapsed_ms)
        query_quality = sum(quality_metrics.values()) / len(quality_metrics)

        accuracy_score = (0.20 * execution_success) + (0.40 * result_match) + (0.40 * query_quality)

        return {
            "question": question,
            "generated_sql": generated.sql,
            "expected_sql": expected_sql,
            "generated_elapsed_ms": generated.elapsed_ms,
            "execution_success": execution_success,
            "result_match": result_match,
            "quality_metrics": quality_metrics,
            "query_quality": query_quality,
            "accuracy_score": round(accuracy_score, 4),
        }

    def _query_quality_metrics(self, sql: str, elapsed_ms: float) -> dict[str, int]:
        normalized = sql.lower()
        has_join = " join " in normalized
        has_cross_join = "cross join" in normalized

        return {
            "uses_proper_joins": int(not has_cross_join),
            "has_necessary_where": int(" where " in normalized or " group by " in normalized),
            "correct_group_by": int(("sum(" not in normalized and "avg(" not in normalized) or " group by " in normalized),
            "efficient_indexing": int(has_join or " where " in normalized),
            "execution_time": int(elapsed_ms < 1000),
        }

    def _append_history(
        self,
        question: str,
        sql: str,
        elapsed_ms: float,
        success: bool = True,
        error: str | None = None,
    ) -> None:
        entry = QueryHistoryEntry(
            question=question,
            sql=sql,
            elapsed_ms=elapsed_ms,
            success=success,
            error=error,
            created_at=time.time(),
        )
        self.history.append(entry)
        if self.history_file:
            self._flush_history()

    def _flush_history(self) -> None:
        if not self.history_file:
            return
        payload = [asdict(item) for item in self.history]
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.history_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    @staticmethod
    def _normalize_question(value: str) -> str:
        return " ".join(value.strip().split())


def extract_sql_from_response(response_text: str) -> str:
    """Extract SQL from markdown code blocks or plain text responses."""
    code_block_match = re.search(r"```(?:sql)?\s*(.*?)\s*```", response_text, flags=re.IGNORECASE | re.DOTALL)
    if code_block_match:
        return code_block_match.group(1).strip()
    return response_text.strip()
