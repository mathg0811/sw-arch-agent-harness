from __future__ import annotations

import os

import pytest

from app_harness.apps.sample_app.main import build_default_adapter, run_app

pytestmark = pytest.mark.hil


def test_sample_app_hil_bench_template() -> None:
    """Hardware-in-the-Loop (HIL) test skeleton.

    Excluded from PR CI; executed on a dedicated hardware bench with HIL_BENCH_READY=1.
    Fill in the 3 phases below when integrating physical hardware:
      1) Hardware initialization and safety connection check (pre-flight)
      2) App scenario execution with real hardware adapters and timing/signal KPI verification
      3) Unconditional safe stop and resource teardown regardless of exceptions (finally / fixture)
    """
    if os.environ.get("HIL_BENCH_READY") != "1":
        pytest.skip("HIL bench hardware not attached (set HIL_BENCH_READY=1 on dedicated runner)")

    adapter = build_default_adapter()
    result = run_app(values=(1.0, 2.0, 3.0), timeout_ms=1000, adapter=adapter)
    assert result.score == pytest.approx(2.0, abs=1e-6)
