import pytest

from dspy_starter.tools import _safe_python_math


def test_safe_python_math_expression():
    assert _safe_python_math("sqrt(81) + 9") == "18.0"


def test_safe_python_math_assignment_and_print():
    code = "population = 67_000_000\nprizes = 2\nprint(population * prizes)"

    assert _safe_python_math(code) == "134000000"


def test_safe_python_math_blocks_imports():
    with pytest.raises(ValueError, match="Only assignments"):
        _safe_python_math("import os")

