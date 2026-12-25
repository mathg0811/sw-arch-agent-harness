from __future__ import annotations

from app_harness.adapters.sample_adapter import InMemorySampleAdapter
from app_harness.apps.sample_app.flow import execute_sample_flow
from app_harness.modules.sample_module import AdapterProtocol, SampleOutput
from app_harness.shared.types import Milliseconds, NormalizedVector


def build_default_adapter() -> InMemorySampleAdapter:
    """Composition root factory: instantiate heavy adapters once at app startup."""
    return InMemorySampleAdapter()


def run_app(
    values: NormalizedVector,
    timeout_ms: Milliseconds = 1000,
    *,
    adapter: AdapterProtocol | None = None,
) -> SampleOutput:
    """Application entry point."""
    resolved_adapter = adapter if adapter is not None else build_default_adapter()
    return execute_sample_flow(values=values, adapter=resolved_adapter, timeout_ms=timeout_ms)


if __name__ == "__main__":
    shared_adapter = build_default_adapter()
    output = run_app(values=(1.0, 2.0, 3.0), timeout_ms=1000, adapter=shared_adapter)
    print(f"score={output.score} items={output.items}")
