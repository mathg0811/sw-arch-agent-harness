from __future__ import annotations

from types import SimpleNamespace

import pytest

from app_harness.modules.sample_module._funcs.validation import (
    validate_adapter_output,
    validate_module_inputs,
)
from app_harness.shared.errors import ContractViolationError, InvalidInputError

pytestmark = pytest.mark.unit


def test_validate_module_inputs_accepts_valid_vector_and_timeout() -> None:
    assert validate_module_inputs([1, 2.5], timeout_ms=500) == (1.0, 2.5)


def test_validate_module_inputs_rejects_bool_timeout() -> None:
    with pytest.raises(InvalidInputError):
        validate_module_inputs([1.0], timeout_ms=True)


@pytest.mark.parametrize(
    "bad_raw",
    [
        SimpleNamespace(score=1.0, items=(1.0, 2.0)),
        SimpleNamespace(score=float("nan"), items=[1.0]),
        SimpleNamespace(score=1.0, items=[float("inf")]),
        SimpleNamespace(score="bad", items=[1.0]),
        (1.0, [1.0]),
    ],
)
def test_validate_adapter_output_rejects_schema_violations(bad_raw: object) -> None:
    with pytest.raises(ContractViolationError):
        validate_adapter_output(bad_raw)
