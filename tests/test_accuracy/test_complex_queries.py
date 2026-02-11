from __future__ import annotations

import pytest

from src.accuracy_cases import ACCURACY_CASES

COMPLEX_CASES = [case for case in ACCURACY_CASES if case.category == "complex"]


@pytest.mark.parametrize("case", COMPLEX_CASES, ids=lambda case: case.question)
def test_complex_accuracy(text2sql_engine, case) -> None:
    result = text2sql_engine.evaluate_accuracy(case.question, case.expected_sql)

    assert result["execution_success"] == 1
    assert result["result_match"] == 1
    assert result["accuracy_score"] >= 0.8
