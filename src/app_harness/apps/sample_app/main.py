from __future__ import annotations

import logging
import time
import uuid

from app_harness.adapters.sample_adapter import InMemorySampleAdapter
from app_harness.apps.sample_app.config import AppConfig, load_config
from app_harness.apps.sample_app.flow import execute_sample_flow
from app_harness.modules.sample_module import AdapterProtocol, SampleOutput
from app_harness.shared.logging import configure_logging, log_event
from app_harness.shared.types import Milliseconds, NormalizedVector


def build_default_adapter(
    config: AppConfig | None = None,
    *,
    logger: logging.Logger | None = None,
) -> InMemorySampleAdapter:
    """Composition root factory: instantiate adapters from validated AppConfig."""
    cfg = config if config is not None else AppConfig()
    return InMemorySampleAdapter(
        simulated_delay_ms=cfg.adapter_simulated_delay_ms,
        logger=logger,
    )


def run_app(
    values: NormalizedVector,
    timeout_ms: Milliseconds | None = None,
    *,
    adapter: AdapterProtocol | None = None,
    config: AppConfig | None = None,
    logger: logging.Logger | None = None,
) -> SampleOutput:
    """Application entry point with structured boundary logging and Fail-Fast config."""
    cfg = config if config is not None else AppConfig()
    resolved_timeout = timeout_ms if timeout_ms is not None else cfg.default_timeout_ms
    resolved_adapter = (
        adapter if adapter is not None else build_default_adapter(cfg, logger=logger)
    )
    app_logger = logger or logging.getLogger("app_harness.apps.sample_app")
    run_id = uuid.uuid4().hex[:12]
    started = time.perf_counter()

    log_event(
        app_logger,
        logging.INFO,
        "app.run.started",
        run_id=run_id,
        timeout_ms=resolved_timeout,
    )
    try:
        output = execute_sample_flow(
            values=values,
            adapter=resolved_adapter,
            timeout_ms=resolved_timeout,
        )
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        log_event(
            app_logger,
            logging.ERROR,
            "app.run.failed",
            run_id=run_id,
            error_type=type(exc).__name__,
            elapsed_ms=round(elapsed_ms, 3),
        )
        raise

    elapsed_ms = (time.perf_counter() - started) * 1000.0
    log_event(
        app_logger,
        logging.INFO,
        "app.run.completed",
        run_id=run_id,
        score=output.score,
        elapsed_ms=round(elapsed_ms, 3),
    )
    return output


if __name__ == "__main__":
    app_config = load_config()
    root_logger = configure_logging(app_config.log_level)
    shared_adapter = build_default_adapter(app_config, logger=root_logger)
    result = run_app(
        values=(1.0, 2.0, 3.0),
        adapter=shared_adapter,
        config=app_config,
        logger=root_logger,
    )
    print(f"score={result.score} items={result.items}")
