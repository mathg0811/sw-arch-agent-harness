from __future__ import annotations

import pytest

from tests.architecture._registry import (
    GATE_REGISTRY,
    REPO_ROOT,
    GateSpec,
    format_gate_failure,
)


@pytest.mark.parametrize("spec", GATE_REGISTRY, ids=lambda s: s.gate_id)
def test_architecture_gate(spec: GateSpec) -> None:
    violations = spec.check(REPO_ROOT)
    assert not violations, format_gate_failure(spec, violations)
