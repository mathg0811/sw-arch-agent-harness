from __future__ import annotations

import json
import logging
from datetime import UTC, datetime


class StructuredJsonFormatter(logging.Formatter):
    """Zero-dependency JSON log formatter (replaceable with structlog/OpenTelemetry)."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": record.getMessage(),
        }
        extra = getattr(record, "structured_fields", None)
        if isinstance(extra, dict) and extra:
            payload["fields"] = dict(extra)
        if record.exc_info:
            exc_type = record.exc_info[0]
            if exc_type is not None:
                payload["exc_type"] = exc_type.__name__
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(
    level: str = "INFO",
    *,
    logger_name: str = "app_harness",
) -> logging.Logger:
    """Configure a structured JSON logger at the app boundary."""
    logger = logging.getLogger(logger_name)
    numeric_level = getattr(logging, level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f"unsupported log level: {level!r}")
    logger.setLevel(numeric_level)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(StructuredJsonFormatter())
        logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_event(
    logger: logging.Logger,
    level: int,
    event: str,
    /,
    **fields: object,
) -> None:
    """Emit a structured log record with explicit key-value context fields."""
    logger.log(level, event, extra={"structured_fields": fields})
