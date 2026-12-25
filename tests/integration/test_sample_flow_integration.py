from __future__ import annotations

import pytest

from app_harness.adapters.sample_adapter import InMemorySampleAdapter
from app_harness.apps.sample_app.flow import execute_sample_flow
from app_harness.shared.errors import InvalidInputError

pytestmark = pytest.mark.integration


def test_sample_flow_wires_module_and_real_adapter_end_to_end() -> None:
    adapter = InMemorySampleAdapter()
    output = execute_sample_flow(values=(2.0, 4.0, 6.0), adapter=adapter, timeout_ms=500)
    assert output.score == pytest.approx(4.0, abs=1e-9)
    assert output.items == [2.0, 4.0, 6.0]


def test_sample_flow_propagates_contract_error_without_swallowing() -> None:
    adapter = InMemorySampleAdapter()
    with pytest.raises(InvalidInputError):
        execute_sample_flow(values=(1.0, float("nan")), adapter=adapter, timeout_ms=500)
