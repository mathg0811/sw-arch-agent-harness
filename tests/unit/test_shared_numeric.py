from __future__ import annotations

import pytest

from app_harness.shared.errors import InvalidInputError
from app_harness.shared.funcs.numeric import (
    compute_mean,
    ensure_finite_float,
    ensure_finite_vector,
    ensure_positive_int,
)

pytestmark = pytest.mark.unit


def test_ensure_positive_int_accepts_positive_value() -> None:
    assert ensure_positive_int(10, field_name="timeout_ms") == 10


@pytest.mark.parametrize("bad_value", [0, -1, True, False, 1.5, "10"])
def test_ensure_positive_int_rejects_invalid_values(bad_value: object) -> None:
    with pytest.raises(InvalidInputError):
        ensure_positive_int(bad_value, field_name="timeout_ms")


@pytest.mark.parametrize(
    "bad_float",
    [float("nan"), float("inf"), float("-inf"), 10**400, True, "1.0"],
)
def test_ensure_finite_float_rejects_non_finite_overflow_or_wrong_type(bad_float: object) -> None:
    with pytest.raises(InvalidInputError):
        ensure_finite_float(bad_float, field_name="score")


@pytest.mark.parametrize("bad_vector", [5, None, "123", b"123", ()])
def test_ensure_finite_vector_rejects_non_sequence_or_empty(bad_vector: object) -> None:
    with pytest.raises(InvalidInputError):
        ensure_finite_vector(bad_vector, field_name="values")


def test_ensure_finite_vector_normalizes_ints_to_floats() -> None:
    assert ensure_finite_vector([1, 2, 3], field_name="values") == (1.0, 2.0, 3.0)


def test_compute_mean_returns_expected_average() -> None:
    assert compute_mean([2.0, 4.0, 6.0]) == pytest.approx(4.0, abs=1e-9)
