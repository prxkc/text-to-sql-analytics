from __future__ import annotations

import pytest

from src.accuracy_cases import ACCURACY_CASES

SIMPLE_CASES = [case for case in ACCURACY_CASES if case.category == "simple"]


@pytest.mark.parametrize("case", SIMPLE_CASES, ids=lambda case: case.question)
def test_simple_accuracy(text2sql_engine, case) -> None:
    result = text2sql_engine.evaluate_accuracy(case.question, case.expected_sql)

    assert result["execution_success"] == 1
    assert result["result_match"] == 1
    assert result["accuracy_score"] >= 0.8
