#!/usr/bin/env python3
"""Initialize database schema and seed data."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.database import DatabaseManager


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Setup Text2SQL database")
    parser.add_argument(
        "--database-url",
        default="sqlite:///./text2sql.db",
        help="SQLAlchemy database URL",
    )
    parser.add_argument(
        "--schema",
        default="data/schema/schema.sql",
        help="Path to schema SQL file",
    )
    parser.add_argument(
        "--seed",
        default="data/schema/seed.sql",
        help="Path to seed SQL file",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    db = DatabaseManager(args.database_url)

    schema_path = Path(args.schema)
    seed_path = Path(args.seed)

    db.execute_script(schema_path)
    db.execute_script(seed_path)

    print(f"Database initialized successfully using {schema_path} and {seed_path}")


if __name__ == "__main__":
    main()
