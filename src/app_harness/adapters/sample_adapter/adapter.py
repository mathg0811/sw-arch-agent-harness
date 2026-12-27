from __future__ import annotations

import logging
import time
from collections.abc import Sequence
from dataclasses import dataclass

from app_harness.shared.errors import DependencyTimeoutError
from app_harness.shared.funcs.numeric import compute_mean, ensure_positive_int
from app_harness.shared.logging import log_event
from app_harness.shared.types import FiniteFloat, Milliseconds


@dataclass(frozen=True, slots=True)
class AdapterInferenceResult:
    """Named adapter-owned output DTO (independent of any module types)."""

    score: FiniteFloat
    items: list[FiniteFloat]


class InMemorySampleAdapter:
    """Reference adapter implementing AdapterProtocol structurally without importing modules."""

    def __init__(
        self,
        *,
        simulated_delay_ms: int = 0,
        logger: logging.Logger | None = None,
    ) -> None:
        if isinstance(simulated_delay_ms, bool) or simulated_delay_ms < 0:
            raise ValueError("simulated_delay_ms must be a non-negative integer")
        self._simulated_delay_ms = simulated_delay_ms
        self._logger = logger or logging.getLogger("app_harness.adapters.sample_adapter")

    def infer(
        self,
        values: Sequence[FiniteFloat],
        timeout_ms: Milliseconds,
    ) -> AdapterInferenceResult:
        ensure_positive_int(timeout_ms, field_name="timeout_ms")
        started = time.perf_counter()
        if self._simulated_delay_ms > timeout_ms:
            log_event(
                self._logger,
                logging.WARNING,
                "adapter.infer.timeout",
                timeout_ms=timeout_ms,
                simulated_delay_ms=self._simulated_delay_ms,
            )
            raise DependencyTimeoutError(
                f"in-memory adapter exceeded timeout_ms={timeout_ms} "
                f"(simulated_delay_ms={self._simulated_delay_ms})"
            )
        items = [float(v) for v in values]
        score = compute_mean(items)
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        if elapsed_ms > timeout_ms:
            log_event(
                self._logger,
                logging.WARNING,
                "adapter.infer.timeout",
                timeout_ms=timeout_ms,
                elapsed_ms=round(elapsed_ms, 3),
            )
            raise DependencyTimeoutError(
                f"in-memory adapter elapsed {elapsed_ms:.1f}ms > timeout_ms={timeout_ms}"
            )
        log_event(
            self._logger,
            logging.INFO,
            "adapter.infer.completed",
            item_count=len(items),
            elapsed_ms=round(elapsed_ms, 3),
        )
        return AdapterInferenceResult(score=score, items=items)
