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


def test_structured_json_formatter_emits_valid_json_with_fields() -> None:
    stream = io.StringIO()
    logger = logging.getLogger("test.structured.json")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    logger.propagate = False
    handler = logging.StreamHandler(stream)
    handler.setFormatter(StructuredJsonFormatter())
    logger.addHandler(handler)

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
    assert record["run_id"] == "abc123"
    assert record["elapsed_ms"] == 1.25
    assert "ts" in record


def test_configure_logging_rejects_unknown_level() -> None:
    with pytest.raises(ValueError, match="unsupported log level"):
        configure_logging("NOT_A_LEVEL", logger_name="test.bad.level")
