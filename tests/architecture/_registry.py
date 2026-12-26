from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from tests.architecture._checks import (
    check_layer_boundaries,
    check_no_direct_env_or_io_in_pure_layers,
    check_no_duplicate_helper_functions,
    check_no_module_cycles,
    check_no_private_module_imports,
    check_no_shadow_tool_configs,
    check_no_silent_except_or_noqa_bypass,
    check_no_utf8_bom,
    check_source_line_budget_and_split_names,
    check_src_layout_allowlist,
)
from tests.architecture._contract_checks import (
    check_contract_spec_alignment,
    check_test_integrity,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True, slots=True)
class GateSpec:
    gate_id: str
    check: Callable[[Path], list[str]]
    remediation: str


GATE_REGISTRY: tuple[GateSpec, ...] = (
    GateSpec(
        gate_id="SRC_LAYOUT_ALLOWLIST",
        check=check_src_layout_allowlist,
        remediation=(
            "src/ 아래에는 단일 프로젝트 패키지 폴더(예: src/app_harness/)와 4계층만 허용하며, "
            "컨테이너 __init__.py에 코드를 넣거나 modules/_* 패키지를 만들 수 없습니다."
        ),
    ),
    GateSpec(
        gate_id="LAYER_BOUNDARIES",
        check=check_layer_boundaries,
        remediation=(
            "허용 의존성 방향(apps -> modules / adapters -> shared)을 준수하고, "
            "저장소 루트의 로컬 폴더/모듈을 import하지 마세요."
        ),
    ),
    GateSpec(
        gate_id="NO_PRIVATE_MODULE_IMPORT",
        check=check_no_private_module_imports,
        remediation=(
            "apps 및 타 모듈은 대상 모듈의 공개 진입점(api.py / __init__.py)만 import하세요."
        ),
    ),
    GateSpec(
        gate_id="NO_MODULE_CIRCULAR_DEPENDENCY",
        check=check_no_module_cycles,
        remediation=(
            "모듈 간 순환 참조를 끊고 공용 연산은 shared/funcs/로, 조립은 apps/로 이동하세요."
        ),
    ),
    GateSpec(
        gate_id="NO_DIRECT_ENV_OR_IO",
        check=check_no_direct_env_or_io_in_pure_layers,
        remediation=(
            "환경변수는 apps/에서 Config로 주입하고, 외부 I/O·동적 실행(importlib/os.system)은 "
            "adapters/에 격리하세요."
        ),
    ),
    GateSpec(
        gate_id="NO_SILENT_EXCEPT_OR_NOQA",
        check=check_no_silent_except_or_noqa_bypass,
        remediation="예외 삼킴(broad except, suppress) 및 # noqa / # ruff: noqa 억제를 제거하세요.",
    ),
    GateSpec(
        gate_id="CONTRACT_SPEC_ALIGNMENT",
        check=check_contract_spec_alignment,
        remediation=(
            "contracts/<m>.md의 contract-spec과 api.py 시그니처·반환형·dataclass 필드·"
            "__all__ 및 계약 테스트를 일치시키세요."
        ),
    ),
    GateSpec(
        gate_id="TEST_INTEGRITY",
        check=check_test_integrity,
        remediation=(
            "함수 단위 계층 마커(@pytest.mark.*), pytest.raises(Exception) 금지, "
            "무단 skip/skipif/importorskip 및 conftest skip 훅 금지를 준수하세요."
        ),
    ),
    GateSpec(
        gate_id="BLOAT_AND_SPLIT_NAME_BRAKE",
        check=check_source_line_budget_and_split_names,
        remediation="단일 파일 300줄 초과 및 part_0/연속 번호 분할 파일명을 제거하세요.",
    ),
    GateSpec(
        gate_id="NO_DUPLICATE_HELPER_FUNCTIONS",
        check=check_no_duplicate_helper_functions,
        remediation=(
            "shared/funcs/의 공용 함수를 재사용하거나 중복 헬퍼를 shared/funcs/로 승격하세요."
        ),
    ),
    GateSpec(
        gate_id="NO_SHADOW_TOOL_CONFIGS",
        check=check_no_shadow_tool_configs,
        remediation=(
            "ruff.toml, mypy.ini, pytest.ini, tox.ini, setup.cfg 등 별도 도구 설정 파일을 "
            "제거하고 모든 설정을 pyproject.toml에 단일 유지하세요."
        ),
    ),
    GateSpec(
        gate_id="NO_UTF8_BOM",
        check=check_no_utf8_bom,
        remediation="텍스트 파일은 UTF-8 (BOM 없음)으로 저장하세요.",
    ),
)


def format_gate_failure(spec: GateSpec, violations: list[str]) -> str:
    body = "\n".join(f"  - {item}" for item in violations)
    return (
        f"\n[ARCHITECTURE GATE FAILED: {spec.gate_id}]\n"
        f"{body}\n"
        f"Remediation: {spec.remediation}\n"
        f"Escalation: 규칙 예외가 필요하면 .github/ISSUE_TEMPLATE/architecture_drift.md 로 "
        f"Git Issue를 등록하세요."
    )
