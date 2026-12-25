from __future__ import annotations

from collections.abc import Sequence

from app_harness.shared.errors import ContractViolationError, InvalidInputError
from app_harness.shared.funcs.numeric import (
    ensure_finite_float,
    ensure_finite_vector,
    ensure_positive_int,
)
from app_harness.shared.types import FiniteFloat, Milliseconds, NormalizedVector


def validate_module_inputs(
    values: Sequence[float],
    timeout_ms: Milliseconds,
) -> NormalizedVector:
    """Validate sample_module entry inputs using shared numeric primitives."""
    ensure_positive_int(timeout_ms, field_name="timeout_ms")
    return ensure_finite_vector(values, field_name="values")


def validate_adapter_output(raw_result: object) -> tuple[FiniteFloat, list[FiniteFloat]]:
    """Enforce named adapter output invariants and map violations to ContractViolationError."""
    if not hasattr(raw_result, "score") or not hasattr(raw_result, "items"):
        raise ContractViolationError(
            "adapter output must expose 'score' and 'items' attributes"
        )

    raw_score = raw_result.score
    raw_items = raw_result.items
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
