from __future__ import annotations

import io
import json
import logging

import pytest

from app_harness.shared.logging import (
    StructuredJsonFormatter,
    configure_logging,
    log_event,
)

pytestmark = pytest.mark.unit


def _make_capture_logger(name: str) -> tuple[logging.Logger, io.StringIO]:
    stream = io.StringIO()
    logger = logging.getLogger(name)
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    logger.propagate = False
    handler = logging.StreamHandler(stream)
    handler.setFormatter(StructuredJsonFormatter())
    logger.addHandler(handler)
    return logger, stream


def test_structured_json_formatter_emits_valid_json_with_fields() -> None:
    logger, stream = _make_capture_logger("test.structured.json")

    log_event(
        logger,
        logging.INFO,
        "app.run.completed",
        run_id="abc123",
        elapsed_ms=1.25,
    )

    record = json.loads(stream.getvalue().strip())
    assert record["level"] == "INFO"
    assert record["event"] == "app.run.completed"
    assert record["fields"] == {"run_id": "abc123", "elapsed_ms": 1.25}
    assert "ts" in record


def test_structured_json_formatter_preserves_domain_and_envelope_keys() -> None:
    logger, stream = _make_capture_logger("test.structured.preserve")

    log_event(
        logger,
        logging.INFO,
        "packet.received",
        ts="2020-01-01T00:00:00Z",
        event="sensor_tick",
        module="sample_module",
        filename="frame_001.png",
        process="preprocess",
    )

    record = json.loads(stream.getvalue().strip())
    assert record["ts"] != "2020-01-01T00:00:00Z"
    assert record["event"] == "packet.received"
    assert record["fields"] == {
        "ts": "2020-01-01T00:00:00Z",
        "event": "sensor_tick",
        "module": "sample_module",
        "filename": "frame_001.png",
        "process": "preprocess",
    }


def test_structured_json_formatter_includes_exception_info() -> None:
    logger, stream = _make_capture_logger("test.structured.exception")

    try:
        raise RuntimeError("boom-context")
    except RuntimeError:
        logger.exception("app.unexpected.failure")

    record = json.loads(stream.getvalue().strip())
    assert record["level"] == "ERROR"
    assert record["event"] == "app.unexpected.failure"
    assert record["exc_type"] == "RuntimeError"
    assert "RuntimeError: boom-context" in record["exc_info"]


def test_configure_logging_rejects_unknown_level() -> None:
    with pytest.raises(ValueError, match="unsupported log level"):
        configure_logging("NOT_A_LEVEL", logger_name="test.bad.level")
