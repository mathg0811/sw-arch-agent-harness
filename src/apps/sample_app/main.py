from __future__ import annotations

from apps.sample_app.flow import execute_sample_flow
from modules.sample_module import SampleOutput
from shared.types import Milliseconds, NormalizedVector


def run_app(
    values: NormalizedVector,
    timeout_ms: Milliseconds = 1000,
) -> SampleOutput:
    """Application entry point."""
    return execute_sample_flow(values=values, timeout_ms=timeout_ms)
