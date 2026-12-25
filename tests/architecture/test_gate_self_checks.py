from __future__ import annotations

import json
from pathlib import Path

from tests.architecture._checks import (
    check_contract_spec_alignment,
    check_layer_boundaries,
    check_no_direct_env_or_io_in_pure_layers,
    check_no_duplicate_helper_functions,
    check_no_module_cycles,
    check_no_private_module_imports,
    check_no_silent_except_or_noqa_bypass,
    check_source_line_budget_and_split_names,
    check_src_layout_allowlist,
    check_test_integrity,
)

PKG = "demo_pkg"


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _init_pkg(tmp_path: Path) -> Path:
    pkg_root = tmp_path / "src" / PKG
    _write(pkg_root / "__init__.py", "")
    return pkg_root


def test_catches_escape_hatch_dir_and_rogue_module_file(tmp_path: Path) -> None:
    pkg_root = _init_pkg(tmp_path)
    _write(pkg_root / "common" / "hack.py", "x = 1\n")
    _write(pkg_root / "modules" / "rogue.py", "y = 2\n")
    issues = check_src_layout_allowlist(tmp_path)
    assert any("common" in msg for msg in issues)
    assert any("rogue.py" in msg for msg in issues)


def test_catches_multiple_root_packages_under_src(tmp_path: Path) -> None:
    _write(tmp_path / "src" / "pkg_a" / "__init__.py", "")
    _write(tmp_path / "src" / "pkg_b" / "__init__.py", "")
    issues = check_src_layout_allowlist(tmp_path)
    assert any("exactly 1 package" in msg for msg in issues)


def test_catches_from_modules_and_relative_cycles(tmp_path: Path) -> None:
    pkg_root = _init_pkg(tmp_path)
    _write(pkg_root / "modules" / "aa" / "__init__.py", "")
    _write(pkg_root / "modules" / "aa" / "api.py", f"from {PKG}.modules import bb\n")
    _write(pkg_root / "modules" / "bb" / "__init__.py", "")
    _write(pkg_root / "modules" / "bb" / "api.py", "from .. import aa\n")
    cycles = check_no_module_cycles(tmp_path)
    assert cycles, "expected cycle between aa and bb"


def test_catches_app_importing_module_private_funcs(tmp_path: Path) -> None:
    pkg_root = _init_pkg(tmp_path)
    _write(
        pkg_root / "apps" / "app1" / "main.py",
        f"from {PKG}.modules.m1._funcs import helper\n",
    )
    issues = check_no_private_module_imports(tmp_path)
    assert any("_funcs" in msg for msg in issues)


def test_catches_module_io_and_env_access(tmp_path: Path) -> None:
    pkg_root = _init_pkg(tmp_path)
    _write(
        pkg_root / "modules" / "m1" / "api.py",
        "import sqlite3\nfrom os import getenv\nopen('a.txt')\n",
    )
    issues = check_no_direct_env_or_io_in_pure_layers(tmp_path)
    assert any("sqlite3" in msg for msg in issues)
    assert any("os.getenv" in msg for msg in issues)
    assert any("open()" in msg for msg in issues)


def test_catches_multiline_broad_except_suppress_and_noqa(tmp_path: Path) -> None:
    pkg_root = _init_pkg(tmp_path)
    _write(
        pkg_root / "modules" / "m1" / "api.py",
        (
            "import contextlib\n"
            "def f():  # noqa: C901\n"
            "    try:\n"
            "        x = 1\n"
            "    except (ValueError, Exception):\n"
            "        x = 0\n"
            "        return None\n"
            "    with contextlib.suppress(Exception):\n"
            "        pass\n"
        ),
    )
    issues = check_no_silent_except_or_noqa_bypass(tmp_path)
    assert any("C901" in msg for msg in issues)
    assert any("broad except" in msg for msg in issues)
    assert any("suppress" in msg for msg in issues)


def test_catches_numbered_split_filenames_and_duplicate_helpers(tmp_path: Path) -> None:
    pkg_root = _init_pkg(tmp_path)
    _write(pkg_root / "shared" / "funcs" / "numeric.py", "def compute_mean(xs):\n    return 0\n")
    _write(
        pkg_root / "modules" / "m1" / "_funcs" / "part_0.py",
        "def compute_mean(xs):\n    return 0\ndef normalize_vec(xs):\n    return xs\n",
    )
    _write(
        pkg_root / "modules" / "m2" / "_funcs" / "ops.py",
        "def normalize_vec(xs):\n    return xs\n",
    )
    split_issues = check_source_line_budget_and_split_names(tmp_path)
    dup_issues = check_no_duplicate_helper_functions(tmp_path)
    assert any("part_0.py" in msg for msg in split_issues)
    assert any("compute_mean" in msg for msg in dup_issues)
    assert any("normalize_vec" in msg for msg in dup_issues)


def test_catches_contract_signature_and_default_drift(tmp_path: Path) -> None:
    pkg_root = _init_pkg(tmp_path)
    spec = {
        "module": "m1",
        "version": "1.0.0",
        "exports": ["run_m1"],
        "functions": {
            "run_m1": {"params": ["x", "timeout_ms"], "defaults": {"timeout_ms": "1000"}}
        },
        "errors": ["InvalidInputError"],
    }
    _write(tmp_path / "contracts" / "m1.md", f"# m1\n```json\n{json.dumps(spec)}\n```\n")
    _write(pkg_root / "modules" / "m1" / "__init__.py", "__all__ = ['run_m1']\n")
    _write(
        pkg_root / "modules" / "m1" / "api.py",
        "def run_m1(x, timeout_ms=5000, legacy_mode=False):\n    return 0\n",
    )
    _write(tmp_path / "tests" / "contracts" / "test_m1_contract.py", "# empty\n")
    issues = check_contract_spec_alignment(tmp_path)
    assert any("params" in msg for msg in issues)
    assert any("defaults" in msg for msg in issues)
    assert any("0 test_* functions" in msg for msg in issues)


def test_catches_missing_marker_broad_raises_and_skip(tmp_path: Path) -> None:
    _write(
        tmp_path / "tests" / "contracts" / "test_bad_contract.py",
        (
            "import pytest\n"
            "@pytest.mark.skip(reason='lazy')\n"
            "def test_x():\n"
            "    with pytest.raises(Exception):\n"
            "        pass\n"
        ),
    )
    issues = check_test_integrity(tmp_path)
    assert any("missing required" in msg for msg in issues)
    assert any("pytest.raises(Exception)" in msg for msg in issues)
    assert any("pytest.mark.skip" in msg for msg in issues)


def test_catches_module_to_adapter_boundary_violation(tmp_path: Path) -> None:
    pkg_root = _init_pkg(tmp_path)
    _write(pkg_root / "modules" / "m1" / "api.py", f"from {PKG}.adapters.a1 import Client\n")
    issues = check_layer_boundaries(tmp_path)
    assert any("modules->adapters" in msg for msg in issues)
