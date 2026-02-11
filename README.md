# Text2SQL Analytics System

Production-ready Text2SQL analytics platform that converts natural-language questions into SQL, validates and sanitizes SQL for security, executes queries against a Northwind-style relational database, and returns structured results through a FastAPI service.

## Highlights

- Natural language to SQL pipeline with pluggable provider support:
  - `GeminiProvider` for Google Gemini API
  - `RuleBasedProvider` for deterministic offline testing and benchmarking
- Secure SQL validation and enforcement:
  - `SELECT` / `WITH` only
  - blocked DDL/DML/system-table access
  - single-statement restriction
  - automatic row limit enforcement (`<= 1000`)
- Database layer with:
  - configurable timeout (default 5 seconds)
  - schema introspection for prompt context
  - script-based schema/seed initialization
- Data normalization and validation pipeline:
  - Excel/CSV ingestion
  - duplicate/null/type/FK checks
  - normalization metrics report
- Full testing strategy:
  - unit + integration + 20-question accuracy suite
  - **92% total coverage** (pytest-cov)
- Deployment-ready:
  - Dockerfile
  - docker-compose (PostgreSQL + app)
  - env-based configuration

## Architecture

```mermaid
flowchart TD
    Q[User Question] --> API[FastAPI /query]
    API --> ENG[Text2SQLEngine]
    ENG --> SCH[Database Schema Context]
    ENG --> LLM[GeminiProvider / RuleBasedProvider]
    LLM --> SQL[Generated SQL]
    SQL --> VAL[QueryValidator]
    VAL --> DB[DatabaseManager]
    DB --> PG[(PostgreSQL / SQLite)]
    PG --> DB --> API --> OUT[JSON Response]
```

## Tech Stack

- Python 3.10+
- PostgreSQL 14+ (production target)
- SQLite (lightweight local/testing target)
- FastAPI + Uvicorn
- SQLAlchemy + psycopg2
- pandas + openpyxl
- sqlglot + sqlparse
- pytest + pytest-cov

## Database Schema

- Main schema SQL: `data/schema/schema.sql` (PostgreSQL)
- SQLite-compatible test schema: `data/schema/schema_sqlite.sql`
- Seed data: `data/schema/seed.sql`
- Diagram: `data/schema/schema_diagram.md`

The schema includes core Northwind-style entities and relationships:
- `customers`, `orders`, `order_details`, `products`
- `categories`, `suppliers`, `shippers`, `employees`
- plus supporting normalization tables (`regions`, `territories`, etc.)

## Setup

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Set values in `.env`:
- `DATABASE_URL`
- `GEMINI_API_KEY` (optional if using rule-based fallback)
- `GEMINI_MODEL`
- timeout/limit/cache/logging settings

### 3. Initialize database

#### Option A: SQLite (quick local run)

```bash
python3 scripts/setup_database.py \
  --database-url sqlite:///./text2sql.db \
  --schema data/schema/schema_sqlite.sql \
  --seed data/schema/seed.sql
```

#### Option B: PostgreSQL via Docker Compose

```bash
docker compose up -d --build
```

This bootstraps PostgreSQL with:
- `data/schema/schema.sql`
- `data/schema/seed.sql`

### 4. Create read-only database user (PostgreSQL security)

```bash
psql -h localhost -U text2sql_user -d text2sql -f data/schema/read_only_user.sql
```

Edit password placeholder in `data/schema/read_only_user.sql` before execution.

## Run the API

```bash
python3 -m src
```

Server:
- `http://localhost:8000`
- Health: `GET /health`
- Query: `POST /query`
- History: `GET /history`

### Example API call

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the total revenue per product category?"}'
```

## Testing

Run all tests:

```bash
pytest
```

Coverage report:
- terminal report generated automatically
- HTML report: `htmlcov/index.html`

Latest validated run:
- **69 passed**
- **92% total coverage**

## Accuracy Benchmark

20 benchmark questions are defined in `src/accuracy_cases.py`:
- 5 simple
- 10 intermediate
- 5 complex

Run evaluation:

```bash
python3 scripts/run_evaluation.py --database-url sqlite:///./text2sql.db
```

Latest results (`evaluation_results.json`):

| Metric | Value |
|---|---:|
| Overall Average Accuracy | 0.992 |
| Simple Category Average | 0.968 |
| Intermediate Category Average | 1.000 |
| Complex Category Average | 1.000 |

## Security Controls

- No secrets hardcoded in source
- Query validator blocks non-SELECT operations
- System table/schema access blocked (`pg_catalog`, `information_schema`)
- Multi-statement SQL blocked
- Max row result cap enforced
- Query timeout support in DB execution path
- Dedicated script for PostgreSQL read-only user

## Deployment

### Container build

```bash
docker build -t text2sql-analytics:1.0.0 .
```

### Compose deployment

```bash
docker compose up -d
```

## Repository Layout

```text
text2sql-analytics/
├── data/
│   ├── raw/
│   └── schema/
├── scripts/
├── src/
├── tests/
│   └── test_accuracy/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── EVALUATION.md
```

## Known Limitations

- Accuracy benchmark currently uses deterministic rule-based SQL generation for reproducibility in automated tests.
- SQLite is used in tests for speed; production target remains PostgreSQL.
- Query quality scoring is heuristic and intentionally simple.

## Future Improvements

- Add LLM self-correction loop with execution feedback
- Add async query execution + queueing for high throughput
- Add semantic schema retriever for better prompt compression
- Add per-tenant auth + audit trail persistence backend
- Add dashboard for query latency and accuracy drift monitoring
