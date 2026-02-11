from __future__ import annotations

from dataclasses import dataclass

from fastapi.testclient import TestClient

from src.api import create_app


def test_health_endpoint(text2sql_engine) -> None:
    app = create_app(text2sql_engine)
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_query_endpoint(text2sql_engine) -> None:
    app = create_app(text2sql_engine)
    client = TestClient(app)

    response = client.post("/query", json={"question": "How many products are currently not discontinued?"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["row_count"] == 1
    assert "sql" in payload


@dataclass
class _DummyHistoryEntry:
    question: str
    sql: str
    elapsed_ms: float
    success: bool
    error: str | None
    created_at: float


class _FailingEngine:
    def __init__(self, error: Exception) -> None:
        self._error = error

    def ask(self, question: str):  # pragma: no cover - runtime behavior asserted through API response
        raise self._error

    def get_history(self):
        return [
            _DummyHistoryEntry(
                question="Q",
                sql="SELECT 1",
                elapsed_ms=1.0,
                success=True,
                error=None,
                created_at=1.0,
            )
        ]


def test_query_endpoint_handles_value_error() -> None:
    app = create_app(_FailingEngine(ValueError("bad input")))  # type: ignore[arg-type]
    client = TestClient(app)

    response = client.post("/query", json={"question": "x"})

    assert response.status_code == 400
    assert response.json()["detail"] == "bad input"


def test_query_endpoint_handles_runtime_error() -> None:
    app = create_app(_FailingEngine(RuntimeError("unsafe sql")))  # type: ignore[arg-type]
    client = TestClient(app)

    response = client.post("/query", json={"question": "x"})

    assert response.status_code == 422
    assert response.json()["detail"] == "unsafe sql"


def test_history_endpoint() -> None:
    app = create_app(_FailingEngine(RuntimeError("unused")))  # type: ignore[arg-type]
    client = TestClient(app)

    response = client.get("/history")

    assert response.status_code == 200
    assert response.json()[0]["sql"] == "SELECT 1"
