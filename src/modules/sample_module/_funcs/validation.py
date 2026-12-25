from __future__ import annotations

from collections.abc import Sequence

from shared.errors import ContractViolationError, InvalidInputError
from shared.funcs.numeric import (
    ensure_finite_float,
    ensure_finite_vector,
    ensure_positive_int,
)
from shared.types import FiniteFloat, Milliseconds, NormalizedVector


def validate_module_inputs(
    values: Sequence[float],
    timeout_ms: Milliseconds,
) -> NormalizedVector:
    """Validate sample_module entry inputs using shared numeric primitives."""
    ensure_positive_int(timeout_ms, field_name="timeout_ms")
    return ensure_finite_vector(values, field_name="values")


def validate_adapter_output(raw_result: object) -> tuple[FiniteFloat, list[FiniteFloat]]:
    """Enforce adapter output invariants and map violations to ContractViolationError."""
    if not isinstance(raw_result, tuple) or len(raw_result) != 2:
        raise ContractViolationError("adapter output must be a (score, items) 2-tuple")

    raw_score, raw_items = raw_result
    try:
        score = ensure_finite_float(raw_score, field_name="adapter.score")
    except InvalidInputError as exc:
        raise ContractViolationError(str(exc)) from exc

    if not isinstance(raw_items, list):
        raise ContractViolationError(
            f"adapter items must be a list, got {type(raw_items).__name__}"
        )

    items: list[FiniteFloat] = []
    for idx, item in enumerate(raw_items):
        try:
            items.append(ensure_finite_float(item, field_name=f"adapter.items[{idx}]"))
        except InvalidInputError as exc:
            raise ContractViolationError(str(exc)) from exc

    return score, items
