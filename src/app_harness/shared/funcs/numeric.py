from __future__ import annotations

import math
from collections.abc import Sequence

from app_harness.shared.errors import InvalidInputError
from app_harness.shared.types import FiniteFloat, NormalizedVector


def ensure_positive_int(value: object, *, field_name: str) -> int:
    """Validate that a value is a strictly positive int (excluding bool)."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise InvalidInputError(f"{field_name} must be a positive int, got {value!r}")
    return value


def ensure_finite_float(value: object, *, field_name: str) -> FiniteFloat:
    """Convert real numeric input to a finite float or raise InvalidInputError."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InvalidInputError(f"{field_name} must be a real number, got {value!r}")
    try:
        converted = float(value)
    except OverflowError as exc:
        raise InvalidInputError(f"{field_name} overflows float range") from exc
    if not math.isfinite(converted):
        raise InvalidInputError(f"{field_name} must be finite, got {value!r}")
    return converted


def ensure_finite_vector(values: object, *, field_name: str) -> NormalizedVector:
    """Validate a non-empty sequence of finite real numbers."""
    if not isinstance(values, Sequence) or isinstance(values, (str, bytes, bytearray)):
        raise InvalidInputError(
            f"{field_name} must be a sequence of numbers, got {type(values).__name__}"
        )
    if not values:
        raise InvalidInputError(f"{field_name} must not be empty")
    return tuple(
        ensure_finite_float(item, field_name=f"{field_name}[{idx}]")
        for idx, item in enumerate(values)
    )


def compute_mean(values: Sequence[float]) -> FiniteFloat:
    """Compute arithmetic mean for a validated non-empty finite sequence."""
    normalized = ensure_finite_vector(values, field_name="values")
    return sum(normalized) / len(normalized)
