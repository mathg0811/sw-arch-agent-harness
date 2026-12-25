from __future__ import annotations

import os

import pytest

from app_harness.apps.sample_app.main import build_default_adapter, run_app

pytestmark = pytest.mark.hil


def test_sample_app_hil_bench_template() -> None:
    """Hardware-in-the-Loop (HIL) test skeleton.

    PR CI에서는 제외되며, 전용 하드웨어 벤치에서 HIL_BENCH_READY=1 환경으로 실행한다.
    실제 장비 연동 시 아래 3단계를 채운다:
      1) 장비 초기화 및 안전 연결 확인 (pre-flight)
      2) 실장비 어댑터를 주입한 앱 시나리오 실행 및 타이밍/신호 KPI 판정
      3) 예외 여부와 무관한 장비 안전 정지 및 리소스 해제 (finally / fixture teardown)
    """
    if os.environ.get("HIL_BENCH_READY") != "1":
        pytest.skip("HIL bench hardware not attached (set HIL_BENCH_READY=1 on dedicated runner)")

    adapter = build_default_adapter()
    result = run_app(values=(1.0, 2.0, 3.0), timeout_ms=1000, adapter=adapter)
    assert result.score == pytest.approx(2.0, abs=1e-6)
