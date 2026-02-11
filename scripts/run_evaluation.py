#!/usr/bin/env python3
"""Run heuristic accuracy evaluation across benchmark questions."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.accuracy_cases import ACCURACY_CASES, RULE_BASED_SQL_MAP
from src.database import DatabaseManager
from src.query_validator import QueryValidator
from src.text2sql_engine import RuleBasedProvider, Text2SQLEngine


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Text2SQL evaluation")
    parser.add_argument(
        "--database-url",
        default="sqlite:///./text2sql.db",
        help="SQLAlchemy database URL",
    )
    parser.add_argument("--timeout", type=int, default=5)
    parser.add_argument("--limit", type=int, default=1000)
    parser.add_argument("--output", default="evaluation_results.json")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    database = DatabaseManager(args.database_url)
    provider = RuleBasedProvider(RULE_BASED_SQL_MAP)
    validator = QueryValidator(max_rows=args.limit)

    engine = Text2SQLEngine(
        database=database,
        llm_provider=provider,
        validator=validator,
        timeout_seconds=args.timeout,
        result_row_limit=args.limit,
        cache_ttl_seconds=0,
    )

    all_results = []
    by_category: dict[str, list[float]] = defaultdict(list)

    for case in ACCURACY_CASES:
        result = engine.evaluate_accuracy(case.question, case.expected_sql)
        all_results.append(result)
        by_category[case.category].append(result["accuracy_score"])

    summary = {
        "overall_avg_accuracy": round(mean(item["accuracy_score"] for item in all_results), 4),
        "category_avg_accuracy": {
            category: round(mean(scores), 4) for category, scores in by_category.items()
        },
        "total_questions": len(all_results),
    }

    payload = {"summary": summary, "results": all_results}
    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)

    print(json.dumps(summary, indent=2))
    print(f"Detailed results written to {args.output}")


if __name__ == "__main__":
    main()
