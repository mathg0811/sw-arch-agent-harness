from __future__ import annotations

import json
from pathlib import Path

import pytest

from app_harness.apps.sample_app.config import AppConfig, load_config
from app_harness.shared.errors import InvalidInputError

pytestmark = pytest.mark.unit


def test_load_config_returns_defaults_when_env_empty() -> None:
    cfg = load_config(env={})
    assert cfg == AppConfig(default_timeout_ms=1000, log_level="INFO", adapter_simulated_delay_ms=0)


def test_load_config_reads_json_file_and_applies_env_override(tmp_path: Path) -> None:
    cfg_path = tmp_path / "app_config.json"
    cfg_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "default_timeout_ms": 2500,
                "log_level": "debug",
                "adapter_simulated_delay_ms": 25,
            }
        ),
        encoding="utf-8",
    )
    cfg = load_config(
        config_file=cfg_path,
        env={"APP_TIMEOUT_MS": "750", "APP_LOG_LEVEL": "warning"},
    )
    assert cfg.default_timeout_ms == 750
    assert cfg.log_level == "WARNING"
    assert cfg.adapter_simulated_delay_ms == 25


@pytest.mark.parametrize(
    "bad_payload",
    [
        json.dumps({"default_timeout_ms": 500}),
        json.dumps({"schema_version": 2, "default_timeout_ms": 500}),
        json.dumps({"schema_version": True, "default_timeout_ms": 500}),
        json.dumps([1, 2, 3]),
        "{not-valid-json",
    ],
)
def test_load_config_rejects_invalid_file_schema_or_json(
    tmp_path: Path,
    bad_payload: str,
) -> None:
    cfg_path = tmp_path / "bad.json"
    cfg_path.write_text(bad_payload, encoding="utf-8")
    with pytest.raises(InvalidInputError):
        load_config(config_file=cfg_path, env={})


def test_load_config_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(InvalidInputError):
        load_config(config_file=tmp_path / "missing.json", env={})


def test_load_config_rejects_unknown_config_keys_fail_fast(tmp_path: Path) -> None:
    cfg_path = tmp_path / "typo.json"
    cfg_path.write_text(
        json.dumps({"schema_version": 1, "default_timeout_mss": 500}),
        encoding="utf-8",
    )
    with pytest.raises(InvalidInputError, match="unknown config file key"):
        load_config(config_file=cfg_path, env={})


@pytest.mark.parametrize(
    "bad_env",
    [
        {"APP_TIMEOUT_MS": "0"},
        {"APP_TIMEOUT_MS": "-50"},
        {"APP_TIMEOUT_MS": "abc"},
        {"APP_LOG_LEVEL": "VERBOSE"},
        {"APP_ADAPTER_DELAY_MS": "-1"},
    ],
)
def test_load_config_rejects_invalid_env_values_fail_fast(bad_env: dict[str, str]) -> None:
    with pytest.raises(InvalidInputError):
        load_config(env=bad_env)
