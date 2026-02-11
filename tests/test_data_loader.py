from __future__ import annotations

import pandas as pd
import pytest

from src.data_loader import DataLoader


def test_load_valid_excel_file(tmp_path) -> None:
    file_path = tmp_path / "northwind.xlsx"

    with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
        pd.DataFrame({"ID": [1, 2], "Name": ["A", "B"]}).to_excel(
            writer, sheet_name="Products", index=False
        )
        pd.DataFrame({"ID": [1], "Company Name": ["Acme"]}).to_excel(
            writer, sheet_name="Suppliers", index=False
        )

    loader = DataLoader()
    frames = loader.load_excel(file_path)

    assert set(frames) == {"products", "suppliers"}
    assert list(frames["products"].columns) == ["id", "name"]


def test_handle_missing_values() -> None:
    loader = DataLoader()
    frames = {
        "products": pd.DataFrame(
            {
                "id": [1, 2],
                "name": ["Chai", None],
                "supplier_id": [1, 1],
            }
        )
    }

    issues = loader.validate_dataset(frames)

    assert any(issue.issue_type == "missing_values" for issue in issues)


def test_data_type_validation() -> None:
    loader = DataLoader()
    frames = {"products": pd.DataFrame({"id": [1, 2], "supplier_id": ["x", "y"]})}

    issues = loader.validate_dataset(frames, expected_types={"products": {"supplier_id": "int"}})

    assert any(issue.issue_type == "type_mismatch" for issue in issues)


def test_foreign_key_detection() -> None:
    loader = DataLoader()
    frames = {
        "products": pd.DataFrame({"id": [1], "supplier_id": [1]}),
        "suppliers": pd.DataFrame({"id": [1]}),
    }

    foreign_keys = loader.detect_foreign_keys(frames)

    assert ("products", "supplier_id", "suppliers", "id") in foreign_keys


def test_duplicate_row_detection() -> None:
    loader = DataLoader()
    frames = {
        "products": pd.DataFrame(
            {
                "id": [1, 1],
                "name": ["Chai", "Chai"],
                "supplier_id": [1, 1],
            }
        )
    }

    issues = loader.validate_dataset(frames)

    assert any(issue.issue_type == "duplicate_rows" for issue in issues)


def test_load_excel_missing_file_raises() -> None:
    loader = DataLoader()
    with pytest.raises(FileNotFoundError):
        loader.load_excel("missing.xlsx")


def test_load_csv_directory_and_cleaning(tmp_path) -> None:
    csv_file = tmp_path / "Order Details.csv"
    pd.DataFrame({"Product ID": [1], "Name ": [" Chai "]}).to_csv(csv_file, index=False)

    loader = DataLoader()
    frames = loader.load_csv_directory(tmp_path)

    assert "order_details" in frames
    assert list(frames["order_details"].columns) == ["product_id", "name"]
    assert frames["order_details"]["name"].iloc[0] == "Chai"


def test_load_csv_directory_missing_path_raises() -> None:
    loader = DataLoader()
    with pytest.raises(FileNotFoundError):
        loader.load_csv_directory("missing-dir")


def test_load_csv_directory_no_files_raises(tmp_path) -> None:
    loader = DataLoader()
    with pytest.raises(ValueError):
        loader.load_csv_directory(tmp_path)


def test_foreign_key_violation_detection() -> None:
    loader = DataLoader()
    frames = {
        "products": pd.DataFrame({"id": [1], "supplier_id": [999]}),
        "suppliers": pd.DataFrame({"id": [1]}),
    }
    issues = loader.validate_dataset(frames)

    assert any(issue.issue_type == "foreign_key_violation" for issue in issues)


def test_type_validation_missing_column_and_float_mismatch() -> None:
    loader = DataLoader()
    frames = {"products": pd.DataFrame({"id": [1], "price": ["10.5"]})}

    issues = loader.validate_dataset(
        frames,
        expected_types={"products": {"missing_col": "int", "price": "float"}},
    )

    assert any(issue.issue_type == "missing_column" for issue in issues)
    assert any(issue.issue_type == "type_mismatch" for issue in issues)


def test_compute_normalization_metrics() -> None:
    loader = DataLoader()
    frames = {
        "products": pd.DataFrame({"id": [1, 1], "supplier_id": [1, 1], "name": ["a", "a"]}),
        "suppliers": pd.DataFrame({"id": [1, None]}),
    }

    metrics = loader.compute_normalization_metrics(frames)

    assert metrics.table_count == 2
    assert metrics.duplicate_rows >= 1
    assert metrics.null_cells >= 1
