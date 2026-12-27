from __future__ import annotations

import io
import json
import logging

import pytest

from app_harness.adapters.sample_adapter import InMemorySampleAdapter
from app_harness.apps.sample_app.config import AppConfig
from app_harness.apps.sample_app.flow import execute_sample_flow
from app_harness.apps.sample_app.main import run_app
from app_harness.shared.errors import DependencyTimeoutError, InvalidInputError
from app_harness.shared.logging import StructuredJsonFormatter

pytestmark = pytest.mark.integration


def _capture_logger(name: str) -> tuple[logging.Logger, io.StringIO]:
    stream = io.StringIO()
    logger = logging.getLogger(name)
    logger.handlers.clear()
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    handler = logging.StreamHandler(stream)
    handler.setFormatter(StructuredJsonFormatter())
    logger.addHandler(handler)
    return logger, stream


def test_sample_flow_wires_module_and_real_adapter_end_to_end() -> None:
    adapter = InMemorySampleAdapter()
    output = execute_sample_flow(values=(2.0, 4.0, 6.0), adapter=adapter, timeout_ms=500)
    assert output.score == pytest.approx(4.0, abs=1e-9)
    assert output.items == [2.0, 4.0, 6.0]


def test_sample_flow_propagates_contract_error_without_swallowing() -> None:
    adapter = InMemorySampleAdapter()
    with pytest.raises(InvalidInputError):
        execute_sample_flow(values=(1.0, float("nan")), adapter=adapter, timeout_ms=500)


def test_run_app_uses_config_and_emits_structured_boundary_logs() -> None:
    logger, stream = _capture_logger("test.integration.app.ok")
    cfg = AppConfig(default_timeout_ms=500, log_level="INFO", adapter_simulated_delay_ms=0)
    output = run_app(values=(1.0, 3.0), config=cfg, logger=logger)
    assert output.score == pytest.approx(2.0, abs=1e-9)

    events = [json.loads(line)["event"] for line in stream.getvalue().splitlines() if line.strip()]
    assert events == ["app.run.started", "adapter.infer.completed", "app.run.completed"]


def test_run_app_logs_failure_and_propagates_timeout_from_config() -> None:
    logger, stream = _capture_logger("test.integration.app.timeout")
    cfg = AppConfig(default_timeout_ms=20, log_level="INFO", adapter_simulated_delay_ms=100)
    with pytest.raises(DependencyTimeoutError):
        run_app(values=(1.0, 2.0), config=cfg, logger=logger)

    records = [json.loads(line) for line in stream.getvalue().splitlines() if line.strip()]
    assert [r["event"] for r in records] == [
        "app.run.started",
        "adapter.infer.timeout",
        "app.run.failed",
    ]
    assert records[-1]["fields"]["error_type"] == "DependencyTimeoutError"
