from __future__ import annotations

import ast
from pathlib import Path

REPO_ROOT = Path(".")
SRC_ROOT = REPO_ROOT / "src"
MODULES_ROOT = SRC_ROOT / "modules"
CONTRACTS_ROOT = REPO_ROOT / "contracts"
CONTRACT_TESTS_ROOT = REPO_ROOT / "tests" / "contracts"
SKIP_DIRS = {
    ".venv",
    ".git",
    ".worktrees",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
}
MAX_SRC_FILE_LINES = 300


def _iter_py_files(layer: str) -> list[Path]:
    target = SRC_ROOT / layer
    if not target.exists():
        return []
    return sorted(target.rglob("*.py"))


def _get_import_targets(path: Path) -> list[tuple[str, str | None, int]]:
    """Return (module_path, imported_name_or_none, relative_level) for all imports."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    results: list[tuple[str, str | None, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                results.append((alias.name, None, 0))
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            for alias in node.names:
                results.append((mod, alias.name, node.level))
    return results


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


def test_modules_and_adapters_do_not_import_apps() -> None:
    violations: list[str] = []
    for layer in ("modules", "adapters"):
        for file_path in _iter_py_files(layer):
            for mod, _, _ in _get_import_targets(file_path):
                if mod.startswith(("apps", "src.apps")):
                    violations.append(f"{file_path}: forbidden import '{mod}'")
    _fail_gate(
        "NO_UPWARD_APP_IMPORT",
        violations,
        "modules/adapters는 apps에 의존할 수 없습니다. 조립·주입은 src/apps/에서 수행하세요.",
    )


def test_modules_do_not_import_adapters() -> None:
    violations: list[str] = []
    for file_path in _iter_py_files("modules"):
        for mod, _, _ in _get_import_targets(file_path):
            if mod.startswith(("adapters", "src.adapters")):
                violations.append(f"{file_path}: forbidden module->adapter import '{mod}'")
    _fail_gate(
        "NO_MODULE_TO_ADAPTER_IMPORT",
        violations,
        "모듈은 어댑터 구현체를 직접 import하지 말고 _ports.py Protocol 주입을 사용하세요.",
    )


def test_adapters_do_not_import_modules() -> None:
    violations: list[str] = []
    for file_path in _iter_py_files("adapters"):
        for mod, _, _ in _get_import_targets(file_path):
            if mod.startswith(("modules", "src.modules")):
                violations.append(f"{file_path}: forbidden adapter->module import '{mod}'")
    _fail_gate(
        "NO_ADAPTER_TO_MODULE_IMPORT",
        violations,
        "어댑터는 modules를 import하지 말고 Protocol 구조적 서브타이핑과 shared 타입만 사용하세요.",
    )


def test_shared_has_no_upward_dependencies() -> None:
    forbidden = ("apps", "modules", "adapters", "src.apps", "src.modules", "src.adapters")
    violations: list[str] = []
    for file_path in _iter_py_files("shared"):
        for mod, _, _ in _get_import_targets(file_path):
            if mod.startswith(forbidden):
                violations.append(f"{file_path}: forbidden import '{mod}'")
    _fail_gate(
        "NO_SHARED_UPWARD_IMPORT",
        violations,
        "src/shared/는 순수 타입·에러·공용 함수만 두며 상위 계층을 import할 수 없습니다.",
    )


def _build_module_dependency_graph() -> dict[str, set[str]]:
    graph: dict[str, set[str]] = {}
    if not MODULES_ROOT.exists():
        return graph
    for child in sorted(MODULES_ROOT.iterdir()):
        if child.is_dir() and not child.name.startswith("_"):
            graph[child.name] = set()
    for file_path in _iter_py_files("modules"):
        parts = file_path.relative_to(MODULES_ROOT).parts
        if len(parts) < 2 or parts[0] not in graph:
            continue
        current = parts[0]
        for mod, _, level in _get_import_targets(file_path):
            if level > 0 or not mod.startswith(("modules.", "src.modules.")):
                continue
            tokens = mod.removeprefix("src.").split(".")
            if len(tokens) >= 2 and tokens[1] in graph and tokens[1] != current:
                graph[current].add(tokens[1])
    return graph


def _find_cycles(graph: dict[str, set[str]]) -> list[str]:
    visited: set[str] = set()
    in_stack: list[str] = []
    cycles: list[str] = []

    def dfs(node: str) -> None:
        visited.add(node)
        in_stack.append(node)
        for nxt in sorted(graph[node]):
            if nxt in in_stack:
                idx = in_stack.index(nxt)
                cycles.append(" -> ".join([*in_stack[idx:], nxt]))
            elif nxt not in visited:
                dfs(nxt)
        in_stack.pop()

    for node in sorted(graph):
        if node not in visited:
            dfs(node)
    return cycles


def test_no_circular_dependencies_between_modules() -> None:
    graph = _build_module_dependency_graph()
    cycles = _find_cycles(graph)
    _fail_gate(
        "NO_MODULE_CIRCULAR_DEPENDENCY",
        cycles,
        "모듈 간 순환 참조를 끊고 공용 타입/함수는 src/shared/로, 조립은 src/apps/로 이동하세요.",
    )


def test_modules_do_not_access_os_environ_directly() -> None:
    violations: list[str] = []
    for file_path in _iter_py_files("modules"):
        tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Attribute)
                and node.attr in {"environ", "getenv"}
                and isinstance(node.value, ast.Name)
                and node.value.id == "os"
            ):
                violations.append(f"{file_path}:{node.lineno}: direct os.{node.attr} access")
            elif isinstance(node, ast.ImportFrom) and node.module == "os":
                for alias in node.names:
                    if alias.name in {"environ", "getenv"}:
                        violations.append(
                            f"{file_path}:{node.lineno}: forbidden 'from os import {alias.name}'"
                        )
    _fail_gate(
        "NO_DIRECT_OS_ENVIRON",
        violations,
        "환경변수는 src/apps/에서 읽어 Config 객체로 모듈에 주입하세요.",
    )


def _check_cross_module_internal(
    file_path: Path,
    parts: tuple[str, ...],
    mod: str,
    imported_name: str | None,
    level: int,
) -> str | None:
    current_module = parts[0]
    if level > 0:
        if level < len(parts):
            return None
        tokens = [t for t in mod.split(".") if t]
        if tokens and tokens[0] != current_module and (
            any(t.startswith("_") for t in tokens[1:])
            or (imported_name is not None and imported_name.startswith("_"))
        ):
            return f"{file_path}: relative cross-module internal import '{'.' * level}{mod}'"
        return None

    if not mod.startswith(("modules.", "src.modules.")):
        return None
    tokens = mod.removeprefix("src.").split(".")
    if len(tokens) < 2 or tokens[1] == current_module:
        return None
    has_private_sub = any(t.startswith("_") for t in tokens[2:])
    has_private_sym = imported_name is not None and imported_name.startswith("_")
    if has_private_sub or has_private_sym:
        target = f"{mod}.{imported_name}" if imported_name else mod
        return f"{file_path}: cross-module internal import '{target}'"
    return None


def test_modules_do_not_import_other_module_internals() -> None:
    violations: list[str] = []
    for file_path in _iter_py_files("modules"):
        parts = file_path.relative_to(MODULES_ROOT).parts
        if len(parts) < 2:
            continue
        for mod, imported_name, level in _get_import_targets(file_path):
            issue = _check_cross_module_internal(file_path, parts, mod, imported_name, level)
            if issue:
                violations.append(issue)
    _fail_gate(
        "NO_CROSS_MODULE_INTERNAL_IMPORT",
        violations,
        (
            "타 모듈은 공개 진입점(api.py / __init__.py)만 import하세요. "
            "공용 연산은 src/shared/funcs/로 승격하세요."
        ),
    )


def _is_constant_or_empty_literal(node: ast.expr | None) -> bool:
    if node is None:
        return True
    if isinstance(node, ast.Constant) and node.value in {None, 0, ""}:
        return True
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)) and len(node.elts) == 0:
        return True
    return isinstance(node, ast.Dict) and len(node.keys) == 0


def test_no_silent_broad_except_fallback() -> None:
    violations: list[str] = []
    for layer in ("apps", "modules", "adapters", "shared"):
        for file_path in _iter_py_files(layer):
            tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.ExceptHandler) or len(node.body) != 1:
                    continue
                is_broad = node.type is None or (
                    isinstance(node.type, ast.Name)
                    and node.type.id in {"Exception", "BaseException"}
                )
                if not is_broad:
                    continue
                stmt = node.body[0]
                if isinstance(stmt, ast.Pass):
                    violations.append(f"{file_path}:{node.lineno}: broad except with pass")
                elif isinstance(stmt, ast.Return) and _is_constant_or_empty_literal(stmt.value):
                    violations.append(
                        f"{file_path}:{node.lineno}: broad except returning silent fallback"
                    )
    _fail_gate(
        "NO_SILENT_EXCEPT_FALLBACK",
        violations,
        "예외를 삼키고 기본값으로 치환하지 말고 표준 에러(src/shared/errors.py)로 명시 전파하세요.",
    )


def test_contract_files_have_matching_contract_tests_and_modules() -> None:
    violations: list[str] = []
    if CONTRACTS_ROOT.exists():
        for contract_file in sorted(CONTRACTS_ROOT.glob("*.md")):
            if contract_file.name == "README.md" or contract_file.name.startswith("_"):
                continue
            mod_name = contract_file.stem
            expected_test = CONTRACT_TESTS_ROOT / f"test_{mod_name}_contract.py"
            expected_api = MODULES_ROOT / mod_name / "api.py"
            if not expected_test.exists():
                violations.append(f"{contract_file} -> missing {expected_test}")
            if not expected_api.exists():
                violations.append(f"{contract_file} -> missing {expected_api}")

    if MODULES_ROOT.exists():
        for mod_dir in sorted(MODULES_ROOT.iterdir()):
            if not mod_dir.is_dir() or mod_dir.name.startswith("_"):
                continue
            expected_contract = CONTRACTS_ROOT / f"{mod_dir.name}.md"
            if not expected_contract.exists():
                violations.append(f"{mod_dir} -> missing contract {expected_contract}")
    _fail_gate(
        "CONTRACT_MODULE_TEST_MAPPING",
        violations,
        (
            "모든 모듈은 contracts/<m>.md, src/modules/<m>/api.py, "
            "tests/contracts/test_<m>_contract.py 1:1 매핑이 필요합니다."
        ),
    )


def test_source_files_stay_within_line_budget() -> None:
    violations: list[str] = []
    for layer in ("apps", "modules", "adapters", "shared"):
        for file_path in _iter_py_files(layer):
            line_count = len(file_path.read_text(encoding="utf-8").splitlines())
            if line_count > MAX_SRC_FILE_LINES:
                violations.append(
                    f"{file_path}: {line_count} lines (limit: {MAX_SRC_FILE_LINES})"
                )
    _fail_gate(
        "BLOAT_BRAKE_MAX_LINES",
        violations,
        "파일이 300줄을 초과했습니다. 땜질 분기를 정리하거나 _funcs/ 또는 독립 모듈로 분리하세요.",
    )


def test_no_utf8_bom_in_tracked_text_files() -> None:
    bom = b"\xef\xbb\xbf"
    violations: list[str] = []
    for suffix in ("*.py", "*.md", "*.toml", "*.yml", "*.yaml"):
        for path in sorted(REPO_ROOT.rglob(suffix)):
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.read_bytes().startswith(bom):
                violations.append(f"{path}: contains UTF-8 BOM")
    _fail_gate(
        "NO_UTF8_BOM",
        violations,
        "텍스트 파일은 UTF-8 (BOM 없음)으로 저장하세요.",
    )
