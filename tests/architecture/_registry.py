from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from tests.architecture._baseline import NON_BASELINABLE_GATES, findings_from_messages
from tests.architecture._checks import (
    GateFinding,
    check_layer_boundaries,
    check_layer_boundaries_findings,
    check_no_direct_env_or_io_in_pure_layers,
    check_no_direct_env_or_io_in_pure_layers_findings,
    check_no_duplicate_helper_functions,
    check_no_duplicate_helper_functions_findings,
    check_no_module_cycles,
    check_no_module_cycles_findings,
    check_no_private_module_imports,
    check_no_private_module_imports_findings,
    check_no_shadow_tool_configs,
    check_no_silent_except_or_noqa_bypass,
    check_no_silent_except_or_noqa_bypass_findings,
    check_no_utf8_bom,
    check_source_line_budget_and_split_names,
    check_source_line_budget_and_split_names_findings,
    check_src_layout_allowlist,
)
from tests.architecture._contract_checks import (
    check_contract_spec_alignment,
    check_contract_spec_alignment_findings,
    check_test_integrity,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True, slots=True)
class GateSpec:
    gate_id: str
    check: Callable[[Path], list[str]]
    remediation: str
    collect: Callable[[Path], list[GateFinding]] | None = None

    def run_findings(self, repo_root: Path) -> list[GateFinding]:
        if self.collect is not None:
            return self.collect(repo_root)
        if self.gate_id not in NON_BASELINABLE_GATES:
            raise RuntimeError(
                f"baselinable gate '{self.gate_id}' must define a structured collect() function"
            )
        return findings_from_messages(self.check(repo_root))


GATE_REGISTRY: tuple[GateSpec, ...] = (
    GateSpec(
        gate_id="SRC_LAYOUT_ALLOWLIST",
        check=check_src_layout_allowlist,
        remediation=(
            "Allow only a single project package (e.g., src/app_harness/) and 4 layers under "
            "src/; do not place code in container __init__.py files or create modules/_* packages."
        ),
    ),
    GateSpec(
        gate_id="LAYER_BOUNDARIES",
        check=check_layer_boundaries,
        collect=check_layer_boundaries_findings,
        remediation=(
            "Follow allowed dependency directions (apps -> modules / adapters -> shared), "
            "do not import local repo-root packages/modules, keep shared/ and module "
            "interfaces outside _funcs/ limited to stdlib or [tool.arch_harness] "
            "boundary_primitives, and declare third-party compute helpers used in "
            "shared/funcs/ under shared_compute_libraries."
        ),
    ),
    GateSpec(
        gate_id="NO_PRIVATE_MODULE_IMPORT",
        check=check_no_private_module_imports,
        collect=check_no_private_module_imports_findings,
        remediation=(
            "Apps and other modules must import only public module entry points "
            "(api.py / __init__.py)."
        ),
    ),
    GateSpec(
        gate_id="NO_MODULE_CIRCULAR_DEPENDENCY",
        check=check_no_module_cycles,
        collect=check_no_module_cycles_findings,
        remediation=(
            "Break circular module dependencies; move shared logic to shared/funcs/ and "
            "orchestration to apps/."
        ),
    ),
    GateSpec(
        gate_id="NO_DIRECT_ENV_OR_IO",
        check=check_no_direct_env_or_io_in_pure_layers,
        collect=check_no_direct_env_or_io_in_pure_layers_findings,
        remediation=(
            "Inject env/config only from apps/, keep external I/O out of modules/, shared/, "
            "and apps/*/flow.py, and remove print() from modules/ and shared/."
        ),
    ),
    GateSpec(
        gate_id="NO_SILENT_EXCEPT_OR_NOQA",
        check=check_no_silent_except_or_noqa_bypass,
        collect=check_no_silent_except_or_noqa_bypass_findings,
        remediation=(
            "Remove silent exception swallowing (broad except, suppress) and "
            "# noqa / # ruff: noqa suppressions."
        ),
    ),
    GateSpec(
        gate_id="CONTRACT_SPEC_ALIGNMENT",
        check=check_contract_spec_alignment,
        collect=check_contract_spec_alignment_findings,
        remediation=(
            "Align contracts/<m>.md contract-spec with api.py signatures, param_types, "
            "return types, dataclass fields, __all__, and contract tests."
        ),
    ),
    GateSpec(
        gate_id="TEST_INTEGRITY",
        check=check_test_integrity,
        remediation=(
            "Enforce per-function layer markers (@pytest.mark.*), ban pytest.raises(Exception), "
            "ban unauthorized skip/skipif/importorskip, and obey the conftest hook allowlist."
        ),
    ),
    GateSpec(
        gate_id="BLOAT_AND_SPLIT_NAME_BRAKE",
        check=check_source_line_budget_and_split_names,
        collect=check_source_line_budget_and_split_names_findings,
        remediation=(
            "Keep single files under src/ <= 500 lines and remove part_0/consecutive "
            "numbered split filenames."
        ),
    ),
    GateSpec(
        gate_id="NO_DUPLICATE_HELPER_FUNCTIONS",
        check=check_no_duplicate_helper_functions,
        collect=check_no_duplicate_helper_functions_findings,
        remediation=(
            "Reuse existing functions in shared/funcs/, promote pure helpers to shared/funcs/ "
            "(using [tool.arch_harness] shared_compute_libraries if third-party), or keep "
            "shared model definitions in one module."
        ),
    ),
    GateSpec(
        gate_id="NO_SHADOW_TOOL_CONFIGS",
        check=check_no_shadow_tool_configs,
        remediation=(
            "Remove shadow tool config files (ruff.toml, mypy.ini, pytest.ini, tox.ini, "
            "setup.cfg) and keep all tool configuration in pyproject.toml."
        ),
    ),
    GateSpec(
        gate_id="NO_UTF8_BOM",
        check=check_no_utf8_bom,
        remediation="Save all text files as valid UTF-8 without BOM.",
    ),
)


def format_gate_failure(spec: GateSpec, violations: list[str]) -> str:
    body = "\n".join(f"  - {item}" for item in violations)
    return (
        f"\n[ARCHITECTURE GATE FAILED: {spec.gate_id}]\n"
        f"{body}\n"
        f"Remediation: {spec.remediation}\n"
        f"Escalation: If a rule exception is required, open a Git Issue using "
        f".github/ISSUE_TEMPLATE/architecture_drift.md."
    )
