from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from app_harness.shared.types import FiniteFloat, Milliseconds


class AdapterResultProtocol(Protocol):
    """Structural contract for named adapter output objects (no anonymous tuples)."""

    @property
    def score(self) -> FiniteFloat: ...

    @property
    def items(self) -> list[FiniteFloat]: ...


class AdapterProtocol(Protocol):
    """Port required by sample_module; adapters satisfy this structurally without importing it."""

    def infer(
        self,
        values: Sequence[FiniteFloat],
        timeout_ms: Milliseconds,
    ) -> AdapterResultProtocol: ...
