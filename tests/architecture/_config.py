from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

_ALLOWED_KEYS = frozenset({"boundary_primitives", "shared_compute_libraries"})


class ArchHarnessConfigError(ValueError):
    """Raised when [tool.arch_harness] in pyproject.toml is malformed."""


@dataclass(frozen=True, slots=True)
class ArchHarnessConfig:
    """Project-level harness settings loaded from pyproject.toml."""

    boundary_primitives: frozenset[str] = frozenset()
    shared_compute_libraries: frozenset[str] = frozenset()


def _parse_module_name_list(raw: object, *, field_name: str) -> frozenset[str]:
    if not isinstance(raw, list):
        raise ArchHarnessConfigError(
            f"{field_name} must be a list of top-level module name strings"
        )
    names: set[str] = set()
    for item in raw:
        if not isinstance(item, str) or not item.isidentifier():
            raise ArchHarnessConfigError(
                f"invalid {field_name} entry {item!r}: expected valid module identifier"
            )
        names.add(item)
    return frozenset(names)


def load_arch_config(repo_root: Path) -> ArchHarnessConfig:
    """Load and validate [tool.arch_harness] from repo_root/pyproject.toml."""
    pyproject_path = repo_root / "pyproject.toml"
    if not pyproject_path.exists():
        return ArchHarnessConfig()
    try:
        raw_bytes = pyproject_path.read_bytes()
        data = tomllib.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ArchHarnessConfigError(f"failed to parse pyproject.toml: {exc}") from exc

    tool_section = data.get("tool")
    if tool_section is None:
        return ArchHarnessConfig()
    if not isinstance(tool_section, dict):
        raise ArchHarnessConfigError("[tool] in pyproject.toml must be a table")

    section = tool_section.get("arch_harness")
    if section is None:
        return ArchHarnessConfig()
    if not isinstance(section, dict):
        raise ArchHarnessConfigError("[tool.arch_harness] in pyproject.toml must be a table")

    unknown = sorted(set(section) - _ALLOWED_KEYS)
    if unknown:
        allowed = sorted(_ALLOWED_KEYS)
        raise ArchHarnessConfigError(
            f"unknown key(s) in [tool.arch_harness]: {unknown} (allowed: {allowed})"
        )

    boundary_primitives = _parse_module_name_list(
        section.get("boundary_primitives", []),
        field_name="boundary_primitives",
    )
    shared_compute_libraries = _parse_module_name_list(
        section.get("shared_compute_libraries", []),
        field_name="shared_compute_libraries",
    )
    return ArchHarnessConfig(
        boundary_primitives=boundary_primitives,
        shared_compute_libraries=shared_compute_libraries,
    )
