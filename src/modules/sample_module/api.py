from __future__ import annotations

from dataclasses import dataclass

from modules.sample_module._funcs.validation import (
    validate_adapter_output,
    validate_module_inputs,
)
from modules.sample_module._ports import AdapterProtocol
from shared.types import FiniteFloat, Milliseconds, NormalizedVector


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
    normalized = validate_module_inputs(payload.values, timeout_ms)
    raw_result = adapter.infer(normalized, timeout_ms)
    score, items = validate_adapter_output(raw_result)
    return SampleOutput(score=score, items=items)
