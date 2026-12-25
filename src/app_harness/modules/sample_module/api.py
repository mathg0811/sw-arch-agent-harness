from __future__ import annotations

from dataclasses import dataclass

from app_harness.modules.sample_module._funcs.validation import (
    validate_adapter_output,
    validate_module_inputs,
)
from app_harness.modules.sample_module._ports import AdapterProtocol
from app_harness.shared.errors import (
    ContractError,
    DependencyFailureError,
    DependencyTimeoutError,
    InvalidInputError,
)
from app_harness.shared.types import FiniteFloat, Milliseconds, NormalizedVector


@dataclass(frozen=True, slots=True)
class SampleInput:
    values: NormalizedVector


@dataclass(frozen=True, slots=True)
class SampleOutput:
    score: FiniteFloat
    items: list[FiniteFloat]


def run_sample(
    payload: SampleInput,
    adapter: AdapterProtocol,
    timeout_ms: Milliseconds = 1000,
) -> SampleOutput:
    """Public module entry point matching contracts/sample_module.md."""
    if not isinstance(payload, SampleInput):
        raise InvalidInputError(f"payload must be SampleInput, got {type(payload).__name__}")
    normalized = validate_module_inputs(payload.values, timeout_ms)
    try:
        raw_result = adapter.infer(normalized, timeout_ms)
    except ContractError:
        raise
    except TimeoutError as exc:
        raise DependencyTimeoutError(f"adapter timed out after {timeout_ms}ms") from exc
    except Exception as exc:
        raise DependencyFailureError(f"adapter call failed: {type(exc).__name__}") from exc
    score, items = validate_adapter_output(raw_result)
    return SampleOutput(score=score, items=items)
