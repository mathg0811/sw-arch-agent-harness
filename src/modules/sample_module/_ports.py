from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from shared.types import FiniteFloat, Milliseconds


class AdapterProtocol(Protocol):
    """Port required by sample_module; adapters implement this structurally."""

    def infer(
        self,
        values: Sequence[FiniteFloat],
        timeout_ms: Milliseconds,
    ) -> tuple[FiniteFloat, list[FiniteFloat]]: ...
