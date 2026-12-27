from __future__ import annotations

import json
import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from app_harness.shared.errors import InvalidInputError
from app_harness.shared.funcs.numeric import ensure_positive_int
from app_harness.shared.types import Milliseconds

SUPPORTED_CONFIG_SCHEMA_VERSION = 1
ALLOWED_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})
ALLOWED_CONFIG_FILE_KEYS = frozenset(
    {
        "schema_version",
        "default_timeout_ms",
        "log_level",
        "adapter_simulated_delay_ms",
    }
)


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Immutable application configuration validated Fail-Fast at startup."""

    default_timeout_ms: Milliseconds = 1000
    log_level: str = "INFO"
    adapter_simulated_delay_ms: int = 0


def _parse_int_field(raw: object, *, field_name: str, allow_zero: bool = False) -> int:
    if isinstance(raw, bool):
        raise InvalidInputError(f"{field_name} must be an integer, got bool")
    if isinstance(raw, str):
        try:
            parsed = int(raw.strip())
        except ValueError as exc:
            raise InvalidInputError(f"{field_name} must be an integer, got {raw!r}") from exc
    elif isinstance(raw, int):
        parsed = raw
    else:
        raise InvalidInputError(f"{field_name} must be an integer, got {raw!r}")

    if allow_zero:
        if parsed < 0:
            raise InvalidInputError(f"{field_name} must be >= 0, got {parsed}")
        return parsed
    return ensure_positive_int(parsed, field_name=field_name)


def _validate_log_level(raw: object) -> str:
    if not isinstance(raw, str) or raw.strip().upper() not in ALLOWED_LOG_LEVELS:
        allowed = sorted(ALLOWED_LOG_LEVELS)
        raise InvalidInputError(f"log_level must be one of {allowed}, got {raw!r}")
    return raw.strip().upper()


def _load_file_overrides(config_file: Path) -> dict[str, object]:
    if not config_file.exists():
        raise InvalidInputError(f"config file not found: {config_file}")
    try:
        data = json.loads(config_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise InvalidInputError(f"failed to parse config file {config_file}: {exc}") from exc
    if not isinstance(data, dict):
        raise InvalidInputError("config file root must be a JSON object")

    version = data.get("schema_version")
    if isinstance(version, bool) or version != SUPPORTED_CONFIG_SCHEMA_VERSION:
        raise InvalidInputError(
            f"unsupported config schema_version={version!r} "
            f"(expected {SUPPORTED_CONFIG_SCHEMA_VERSION})"
        )
    unknown_keys = sorted(set(data) - ALLOWED_CONFIG_FILE_KEYS)
    if unknown_keys:
        raise InvalidInputError(f"unknown config file key(s): {unknown_keys}")
    return data


def load_config(
    *,
    env: Mapping[str, str] | None = None,
    config_file: Path | None = None,
) -> AppConfig:
    """Load and Fail-Fast validate immutable AppConfig from optional file + env overrides."""
    defaults = AppConfig()
    raw: dict[str, object] = {
        "default_timeout_ms": defaults.default_timeout_ms,
        "log_level": defaults.log_level,
        "adapter_simulated_delay_ms": defaults.adapter_simulated_delay_ms,
    }
    if config_file is not None:
        file_data = _load_file_overrides(config_file)
        for key in ("default_timeout_ms", "log_level", "adapter_simulated_delay_ms"):
            if key in file_data:
                raw[key] = file_data[key]

    source_env: Mapping[str, str] = os.environ if env is None else env
    env_map = {
        "APP_TIMEOUT_MS": "default_timeout_ms",
        "APP_LOG_LEVEL": "log_level",
        "APP_ADAPTER_DELAY_MS": "adapter_simulated_delay_ms",
    }
    for env_key, field_key in env_map.items():
        if env_key in source_env:
            raw[field_key] = source_env[env_key]

    return AppConfig(
        default_timeout_ms=_parse_int_field(
            raw["default_timeout_ms"], field_name="default_timeout_ms"
        ),
        log_level=_validate_log_level(raw["log_level"]),
        adapter_simulated_delay_ms=_parse_int_field(
            raw["adapter_simulated_delay_ms"],
            field_name="adapter_simulated_delay_ms",
            allow_zero=True,
        ),
    )
