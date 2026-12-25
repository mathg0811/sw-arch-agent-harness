from __future__ import annotations

from pathlib import Path

from tests.architecture._checks import (
    check_contract_spec_alignment,
    check_layer_boundaries,
    check_no_direct_env_or_io_in_pure_layers,
    check_no_duplicate_helper_functions,
    check_no_module_cycles,
    check_no_private_module_imports,
    check_no_silent_except_or_noqa_bypass,
    check_no_utf8_bom,
    check_source_line_budget_and_split_names,
    check_src_layout_allowlist,
    check_test_integrity,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def _fail_gate(gate: str, violations: list[str], remediation: str) -> None:
    if not violations:
        return
    body = "\n".join(f"  - {item}" for item in violations)
    msg = (
        f"\n[ARCHITECTURE GATE FAILED: {gate}]\n"
        f"{body}\n"
        f"Remediation: {remediation}\n"
        f"Escalation: 규칙 예외가 필요하면 .github/ISSUE_TEMPLATE/architecture_drift.md 로 "
        f"Git Issue를 등록하세요."
    )
    raise AssertionError(msg)


def test_src_layout_allowlist() -> None:
    _fail_gate(
        "SRC_LAYOUT_ALLOWLIST",
        check_src_layout_allowlist(REPO_ROOT),
        (
            "src/ 아래에는 단일 프로젝트 패키지 폴더(예: src/app_harness/)만 두며, "
            "그 하위는 apps/modules/adapters/shared 4계층만 허용됩니다."
        ),
    )


def test_layer_boundaries() -> None:
    _fail_gate(
        "LAYER_BOUNDARIES",
        check_layer_boundaries(REPO_ROOT),
        "허용 의존성 방향(apps -> modules / adapters -> shared)을 준수하세요.",
    )


def test_no_private_module_imports() -> None:
    _fail_gate(
        "NO_PRIVATE_MODULE_IMPORT",
        check_no_private_module_imports(REPO_ROOT),
        "apps 및 타 모듈은 대상 모듈의 공개 진입점(api.py / __init__.py)만 import하세요.",
    )


def test_no_circular_dependencies_between_modules() -> None:
    _fail_gate(
        "NO_MODULE_CIRCULAR_DEPENDENCY",
        check_no_module_cycles(REPO_ROOT),
        "모듈 간 순환 참조를 끊고 공용 연산은 shared/funcs/로, 조립은 apps/로 이동하세요.",
    )


def test_no_direct_env_or_io_in_pure_layers() -> None:
    _fail_gate(
        "NO_DIRECT_ENV_OR_IO",
        check_no_direct_env_or_io_in_pure_layers(REPO_ROOT),
        "환경변수는 apps/에서 Config로 주입하고, 외부 I/O는 adapters/에 격리하세요.",
    )


def test_no_silent_except_or_noqa_bypass() -> None:
    _fail_gate(
        "NO_SILENT_EXCEPT_OR_NOQA",
        check_no_silent_except_or_noqa_bypass(REPO_ROOT),
        "예외 삼킴(broad except, suppress) 및 # noqa 복잡도 억제 주석을 제거하세요.",
    )


def test_contract_spec_alignment() -> None:
    _fail_gate(
        "CONTRACT_SPEC_ALIGNMENT",
        check_contract_spec_alignment(REPO_ROOT),
        (
            "contracts/<m>.md의 contract-spec과 api.py 시그니처·기본값·__all__ 및 "
            "계약 테스트를 일치시키세요."
        ),
    )


def test_test_integrity() -> None:
    _fail_gate(
        "TEST_INTEGRITY",
        check_test_integrity(REPO_ROOT),
        "계층 마커(@pytest.mark.*) 누락, pytest.raises(Exception), 무단 skip/xfail을 제거하세요.",
    )


def test_source_files_stay_within_line_budget_and_naming() -> None:
    _fail_gate(
        "BLOAT_AND_SPLIT_NAME_BRAKE",
        check_source_line_budget_and_split_names(REPO_ROOT),
        "단일 파일 300줄 초과 및 part_0/part_1 같은 의미 없는 연번 분할 파일명을 제거하세요.",
    )


def test_no_duplicate_helper_functions() -> None:
    _fail_gate(
        "NO_DUPLICATE_HELPER_FUNCTIONS",
        check_no_duplicate_helper_functions(REPO_ROOT),
        "shared/funcs/의 공용 함수를 재사용하거나 중복 헬퍼를 shared/funcs/로 승격하세요.",
    )


def test_no_utf8_bom_in_tracked_text_files() -> None:
    _fail_gate(
        "NO_UTF8_BOM",
        check_no_utf8_bom(REPO_ROOT),
        "텍스트 파일은 UTF-8 (BOM 없음)으로 저장하세요.",
    )
