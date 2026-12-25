from __future__ import annotations

import time
from dataclasses import dataclass

import pytest

from app_harness.apps.sample_app.main import build_default_adapter, run_app
from app_harness.shared.types import FiniteFloat, Milliseconds, NormalizedVector

pytestmark = pytest.mark.sil


@dataclass(frozen=True, slots=True)
class SilScenario:
    name: str
    values: NormalizedVector
    timeout_ms: Milliseconds
    expected_score: FiniteFloat
    atol: float
    max_elapsed_ms: float


SIL_SCENARIOS = [
    SilScenario(
        name="nominal-steady-signal",
        values=(0.5, 1.0, 1.5, 2.0),
        timeout_ms=1000,
        expected_score=1.25,
        atol=1e-9,
        max_elapsed_ms=200.0,
    ),
]


@pytest.mark.parametrize("scenario", SIL_SCENARIOS, ids=lambda s: s.name)
def test_sample_app_sil_scenarios(scenario: SilScenario) -> None:
    adapter = build_default_adapter()
    started = time.perf_counter()
    result = run_app(values=scenario.values, timeout_ms=scenario.timeout_ms, adapter=adapter)
    elapsed_ms = (time.perf_counter() - started) * 1000.0

    assert result.score == pytest.approx(scenario.expected_score, abs=scenario.atol)
    assert len(result.items) == len(scenario.values)
    assert elapsed_ms <= scenario.max_elapsed_ms
