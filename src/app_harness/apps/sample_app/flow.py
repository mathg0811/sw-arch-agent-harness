from __future__ import annotations

from app_harness.modules.sample_module import (
    AdapterProtocol,
    SampleInput,
    SampleOutput,
    run_sample,
)
from app_harness.shared.types import Milliseconds, NormalizedVector


def execute_sample_flow(
    values: NormalizedVector,
    *,
    adapter: AdapterProtocol,
    timeout_ms: Milliseconds = 1000,
) -> SampleOutput:
    """App-layer flow: runs module pipeline with pre-wired adapter (no per-call instantiation)."""
    return run_sample(SampleInput(values=values), adapter=adapter, timeout_ms=timeout_ms)
