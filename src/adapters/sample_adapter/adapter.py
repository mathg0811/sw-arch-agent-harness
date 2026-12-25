from __future__ import annotations

from collections.abc import Sequence

from shared.funcs.numeric import compute_mean
from shared.types import FiniteFloat, Milliseconds


class InMemorySampleAdapter:
    """Reference adapter implementing AdapterProtocol structurally without importing modules."""

    def infer(
        self,
        values: Sequence[FiniteFloat],
        timeout_ms: Milliseconds,
    ) -> tuple[FiniteFloat, list[FiniteFloat]]:
        _ = timeout_ms
        items = [float(v) for v in values]
        return compute_mean(items), items
