from __future__ import annotations

from adapters.sample_adapter import InMemorySampleAdapter
from modules.sample_module import SampleInput, SampleOutput, run_sample
from shared.types import Milliseconds, NormalizedVector


def execute_sample_flow(
    values: NormalizedVector,
    timeout_ms: Milliseconds = 1000,
) -> SampleOutput:
    """App-layer flow: wires concrete adapter into module pipeline (no domain math)."""
    adapter = InMemorySampleAdapter()
    return run_sample(SampleInput(values=values), adapter=adapter, timeout_ms=timeout_ms)
