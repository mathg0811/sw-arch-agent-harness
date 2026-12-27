from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from types import SimpleNamespace
from typing import cast

import pytest

from app_harness.adapters.sample_adapter import InMemorySampleAdapter
from app_harness.modules.sample_module import (
    AdapterProtocol,
    AdapterResultProtocol,
    SampleInput,
    SampleOutput,
    run_sample,
)
from app_harness.shared.errors import (
    ContractViolationError,
    DependencyFailureError,
    DependencyTimeoutError,
    InvalidInputError,
)
from app_harness.shared.types import NormalizedVector

pytestmark = pytest.mark.contract


@dataclass(frozen=True, slots=True)
class _FakeResult:
    score: float
    items: list[float]


class _GoldenFakeAdapter:
    def infer(self, values: Sequence[float], timeout_ms: int) -> _FakeResult:
        _ = timeout_ms
        items = [float(v) for v in values]
        return _FakeResult(score=sum(items) / len(items), items=items)


class _TimeoutAdapter:
    def infer(self, values: Sequence[float], timeout_ms: int) -> _FakeResult:
        raise DependencyTimeoutError(f"timed out after {timeout_ms}ms for {len(values)} values")


class _StdTimeoutErrorAdapter:
    def infer(self, values: Sequence[float], timeout_ms: int) -> _FakeResult:
        _ = (values, timeout_ms)
        raise TimeoutError("socket timed out")


class _ConnectionFailureAdapter:
    def infer(self, values: Sequence[float], timeout_ms: int) -> _FakeResult:
        _ = (values, timeout_ms)
        raise ConnectionError("backend unreachable")


class _BadOutputAdapter:
    def __init__(self, bad_result: object) -> None:
        self._bad_result = bad_result

    def infer(self, values: Sequence[float], timeout_ms: int) -> AdapterResultProtocol:
        _ = (values, timeout_ms)
        return cast(AdapterResultProtocol, self._bad_result)


# 1. Golden valid inputs + 4. Adapter compliance (cross-check fake & real adapters)
@pytest.mark.parametrize(
    "adapter",
    [
        pytest.param(_GoldenFakeAdapter(), id="fake-adapter"),
        pytest.param(InMemorySampleAdapter(), id="real-in-memory-adapter"),
    ],
)
def test_golden_and_adapter_compliance(adapter: AdapterProtocol) -> None:
    result = run_sample(SampleInput(values=(1.0, 2.0, 3.0)), adapter=adapter)
    assert isinstance(result, SampleOutput)
    assert math.isfinite(result.score)
    assert result.score == pytest.approx(2.0, abs=1e-9)
    assert result.items == [1.0, 2.0, 3.0]


# 2. Boundary & negative inputs (non-sequence, overflow, NaN/Inf)
@pytest.mark.parametrize("timeout_ms", [0, -1, -100, True])
def test_non_positive_or_bool_timeout_raises_invalid_input(timeout_ms: int) -> None:
    with pytest.raises(InvalidInputError):
        run_sample(SampleInput(values=(1.0,)), adapter=_GoldenFakeAdapter(), timeout_ms=timeout_ms)


@pytest.mark.parametrize(
    "bad_values",
    [
        (),
        (float("nan"),),
        (1.0, float("inf")),
        (float("-inf"), 2.0),
        (10**400,),
        5,
        "123",
    ],
)
def test_invalid_values_raise_invalid_input(bad_values: object) -> None:
    payload = SampleInput(values=cast(NormalizedVector, bad_values))
    with pytest.raises(InvalidInputError):
        run_sample(payload, adapter=_GoldenFakeAdapter())


# 3. Fault injection (timeout, external connection failure, corrupted adapter output)
@pytest.mark.parametrize(
    "adapter",
    [
        pytest.param(_TimeoutAdapter(), id="contract-timeout"),
        pytest.param(_StdTimeoutErrorAdapter(), id="builtin-timeout"),
        pytest.param(InMemorySampleAdapter(simulated_delay_ms=100), id="real-adapter-timeout"),
    ],
)
def test_adapter_timeout_maps_to_dependency_timeout_error(adapter: AdapterProtocol) -> None:
    with pytest.raises(DependencyTimeoutError):
        run_sample(SampleInput(values=(1.0, 2.0)), adapter=adapter, timeout_ms=10)


def test_adapter_external_error_maps_to_dependency_failure_error() -> None:
    with pytest.raises(DependencyFailureError):
        run_sample(SampleInput(values=(1.0,)), adapter=_ConnectionFailureAdapter())


@pytest.mark.parametrize(
    "bad_result",
    [
        SimpleNamespace(score=float("nan"), items=[1.0]),
        SimpleNamespace(score=float("inf"), items=[1.0]),
        SimpleNamespace(score=1.0, items=None),
        SimpleNamespace(score=1.0, items=[float("nan")]),
        "not-a-result-object",
    ],
)
def test_invalid_adapter_output_raises_contract_violation(bad_result: object) -> None:
    with pytest.raises(ContractViolationError):
        run_sample(SampleInput(values=(1.0,)), adapter=_BadOutputAdapter(bad_result))


# 4. Invariants (stateless & independent across calls)
def test_calls_are_independent_without_mutable_state() -> None:
    adapter = InMemorySampleAdapter()
    first = run_sample(SampleInput(values=(10.0, 20.0)), adapter=adapter)
    second = run_sample(SampleInput(values=(1.0, 3.0)), adapter=adapter)
    assert first.score == pytest.approx(15.0, abs=1e-9)
    assert second.score == pytest.approx(2.0, abs=1e-9)
    assert first.items == [10.0, 20.0]
    assert second.items == [1.0, 3.0]
