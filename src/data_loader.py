"""Data normalization and validation utilities."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass(frozen=True, slots=True)
class DataIssue:
    table: str
    issue_type: str
    details: str
    count: int


@dataclass(frozen=True, slots=True)
class NormalizationMetrics:
    table_count: int
    total_rows: int
    total_columns: int
    duplicate_rows: int
    null_cells: int
    detected_foreign_keys: int


class DataLoader:
    """Loads tabular datasets and produces a 3NF-oriented validation report."""

    def load_excel(self, file_path: str | Path) -> dict[str, pd.DataFrame]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Excel file not found: {path}")

        workbook = pd.ExcelFile(path)
        frames: dict[str, pd.DataFrame] = {}
        for sheet_name in workbook.sheet_names:
            frame = workbook.parse(sheet_name)
            cleaned = self._clean_frame(frame)
            frames[self._normalize_name(sheet_name)] = cleaned
        return frames

    def load_csv_directory(self, directory: str | Path) -> dict[str, pd.DataFrame]:
        path = Path(directory)
        if not path.exists():
            raise FileNotFoundError(f"Directory not found: {path}")

        frames: dict[str, pd.DataFrame] = {}
        for csv_file in sorted(path.glob("*.csv")):
            frame = pd.read_csv(csv_file)
            frames[self._normalize_name(csv_file.stem)] = self._clean_frame(frame)

        if not frames:
            raise ValueError(f"No CSV files found in directory: {path}")

        return frames

    def validate_dataset(
        self,
        frames: dict[str, pd.DataFrame],
        expected_types: dict[str, dict[str, str]] | None = None,
    ) -> list[DataIssue]:
        issues: list[DataIssue] = []
        foreign_keys = self.detect_foreign_keys(frames)

        for table_name, frame in frames.items():
            duplicate_count = int(frame.duplicated().sum())
            if duplicate_count:
                issues.append(
                    DataIssue(
                        table=table_name,
                        issue_type="duplicate_rows",
                        details="Duplicate rows detected",
                        count=duplicate_count,
                    )
                )

            null_count = int(frame.isna().sum().sum())
            if null_count:
                issues.append(
                    DataIssue(
                        table=table_name,
                        issue_type="missing_values",
                        details="NULL cells detected",
                        count=null_count,
                    )
                )

            if expected_types and table_name in expected_types:
                issues.extend(self._validate_types(table_name, frame, expected_types[table_name]))

        for child_table, child_column, parent_table, parent_column in foreign_keys:
            frame = frames[child_table]
            parent = frames[parent_table]
            child_values = frame[child_column].dropna()
            parent_values = set(parent[parent_column].dropna().unique())
            invalid = int((~child_values.isin(parent_values)).sum())

            if invalid:
                issues.append(
                    DataIssue(
                        table=child_table,
                        issue_type="foreign_key_violation",
                        details=(
                            f"{child_table}.{child_column} has values missing in "
                            f"{parent_table}.{parent_column}"
                        ),
                        count=invalid,
                    )
                )

        return issues

    def compute_normalization_metrics(self, frames: dict[str, pd.DataFrame]) -> NormalizationMetrics:
        duplicate_rows = sum(int(frame.duplicated().sum()) for frame in frames.values())
        null_cells = sum(int(frame.isna().sum().sum()) for frame in frames.values())

        return NormalizationMetrics(
            table_count=len(frames),
            total_rows=sum(len(frame) for frame in frames.values()),
            total_columns=sum(len(frame.columns) for frame in frames.values()),
            duplicate_rows=duplicate_rows,
            null_cells=null_cells,
            detected_foreign_keys=len(self.detect_foreign_keys(frames)),
        )

    def detect_foreign_keys(self, frames: dict[str, pd.DataFrame]) -> list[tuple[str, str, str, str]]:
        """
        Detect candidate foreign keys by matching `<table>_id` columns to primary `id` columns.
        """
        foreign_keys: list[tuple[str, str, str, str]] = []

        for table_name, frame in frames.items():
            for column in frame.columns:
                if not column.endswith("_id"):
                    continue
                if column == "id":
                    continue

                parent_table = f"{column[:-3]}s"
                if parent_table in frames and "id" in frames[parent_table].columns:
                    foreign_keys.append((table_name, column, parent_table, "id"))

        return foreign_keys

    def _validate_types(self, table_name: str, frame: pd.DataFrame, expected: dict[str, str]) -> list[DataIssue]:
        issues: list[DataIssue] = []

        for column, expected_type in expected.items():
            if column not in frame.columns:
                issues.append(
                    DataIssue(
                        table=table_name,
                        issue_type="missing_column",
                        details=f"Expected column missing: {column}",
                        count=1,
                    )
                )
                continue

            actual_series = frame[column]
            if expected_type == "int" and not pd.api.types.is_integer_dtype(actual_series.dropna()):
                issues.append(
                    DataIssue(
                        table=table_name,
                        issue_type="type_mismatch",
                        details=f"Column {column} expected int",
                        count=int(actual_series.notna().sum()),
                    )
                )
            elif expected_type == "float" and not pd.api.types.is_float_dtype(actual_series.dropna()):
                issues.append(
                    DataIssue(
                        table=table_name,
                        issue_type="type_mismatch",
                        details=f"Column {column} expected float",
                        count=int(actual_series.notna().sum()),
                    )
                )

        return issues

    def _clean_frame(self, frame: pd.DataFrame) -> pd.DataFrame:
        normalized = frame.copy()
        normalized.columns = [self._normalize_name(str(column)) for column in normalized.columns]

        for column in normalized.columns:
            if normalized[column].dtype == object:
                normalized[column] = normalized[column].apply(
                    lambda value: value.strip() if isinstance(value, str) else value
                )

        return normalized

    @staticmethod
    def _normalize_name(name: str) -> str:
        snake = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip().lower())
        snake = re.sub(r"_+", "_", snake)
        return snake.strip("_")
