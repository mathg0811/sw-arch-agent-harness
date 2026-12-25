from __future__ import annotations

import math
from collections.abc import Sequence
from typing import cast

import pytest

from adapters.sample_adapter import InMemorySampleAdapter
from modules.sample_module import AdapterProtocol, SampleInput, SampleOutput, run_sample
from shared.errors import (
    ContractViolationError,
    DependencyTimeoutError,
    InvalidInputError,
)

pytestmark = pytest.mark.contract


class _GoldenFakeAdapter:
    def infer(self, values: Sequence[float], timeout_ms: int) -> tuple[float, list[float]]:
        _ = timeout_ms
        items = [float(v) for v in values]
        return sum(items) / len(items), items


class _TimeoutAdapter:
    def infer(self, values: Sequence[float], timeout_ms: int) -> tuple[float, list[float]]:
        raise DependencyTimeoutError(f"timed out after {timeout_ms}ms for {len(values)} values")


class _BadOutputAdapter:
    def __init__(self, bad_result: object) -> None:
        self._bad_result = bad_result

    def infer(self, values: Sequence[float], timeout_ms: int) -> tuple[float, list[float]]:
        _ = (values, timeout_ms)
        return cast(tuple[float, list[float]], self._bad_result)


# 1. Golden 정상 입력 + 4. 어댑터 적합성 (Fake & 실제 어댑터 교차 검증)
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


# 2. 경계값·비정상 입력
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
    ],
)
def test_invalid_values_raise_invalid_input(bad_values: tuple[float, ...]) -> None:
    with pytest.raises(InvalidInputError):
        run_sample(SampleInput(values=bad_values), adapter=_GoldenFakeAdapter())


# 3. 결함 주입 (Fault Injection)
def test_adapter_timeout_propagates_dependency_timeout_error() -> None:
    with pytest.raises(DependencyTimeoutError):
        run_sample(SampleInput(values=(1.0, 2.0)), adapter=_TimeoutAdapter(), timeout_ms=50)


@pytest.mark.parametrize(
    "bad_result",
    [
        (float("nan"), [1.0]),
        (float("inf"), [1.0]),
        (1.0, None),
        (1.0, [float("nan")]),
        "not-a-tuple",
    ],
)
def test_invalid_adapter_output_raises_contract_violation(bad_result: object) -> None:
    with pytest.raises(ContractViolationError):
        run_sample(SampleInput(values=(1.0,)), adapter=_BadOutputAdapter(bad_result))


# 4. 불변식 (무상태·호출 간 독립성)
def test_calls_are_independent_without_mutable_state() -> None:
    adapter = InMemorySampleAdapter()
    first = run_sample(SampleInput(values=(10.0, 20.0)), adapter=adapter)
    second = run_sample(SampleInput(values=(1.0, 3.0)), adapter=adapter)
    assert first.score == pytest.approx(15.0, abs=1e-9)
    assert second.score == pytest.approx(2.0, abs=1e-9)
    assert first.items == [10.0, 20.0]
    assert second.items == [1.0, 3.0]
