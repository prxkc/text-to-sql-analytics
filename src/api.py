"""FastAPI application for the Text2SQL service."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.text2sql_engine import Text2SQLEngine


class QueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class QueryResponse(BaseModel):
    sql: str
    row_count: int
    rows: list[dict]
    elapsed_ms: float
    cached: bool


def create_app(engine: Text2SQLEngine) -> FastAPI:
    app = FastAPI(title="Text2SQL Analytics API", version="1.0.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/query", response_model=QueryResponse)
    def run_query(payload: QueryRequest) -> QueryResponse:
        try:
            result = engine.ask(payload.question)
            return QueryResponse(
                sql=result.sql,
                row_count=result.row_count,
                rows=result.rows,
                elapsed_ms=result.elapsed_ms,
                cached=result.cached,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.get("/history")
    def history() -> list[dict]:
        return [entry.__dict__ for entry in engine.get_history()]

    return app
