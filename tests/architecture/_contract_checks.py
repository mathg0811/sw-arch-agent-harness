from __future__ import annotations

import ast
import json
import re
from dataclasses import dataclass
from pathlib import Path

from tests.architecture._checks import (
    GateFinding,
    dir_has_py_files,
    find_package_root,
    is_skipped_rel_path,
    make_finding_key,
    read_utf8_text,
)

_JSON_BLOCK_RE = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL)
_SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
_ALLOWED_CONFTEST_HOOKS = frozenset({"pytest_addoption", "pytest_configure"})


@dataclass(frozen=True, slots=True)
class _ApiFunctionInfo:
    params: list[str]
    param_types: dict[str, str]
    defaults: dict[str, str]
    returns: str | None
    has_varargs: bool
    has_kwargs: bool


def _extract_dunder_all(init_file: Path) -> set[str] | None:
    text = read_utf8_text(init_file)
    if text is None:
        return None
    tree = ast.parse(text, filename=str(init_file))
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            if isinstance(node.value, (ast.List, ast.Tuple, ast.Set)):
                return {
                    elt.value
                    for elt in node.value.elts
                    if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
                }
    return None


def _extract_api_functions(tree: ast.Module) -> dict[str, _ApiFunctionInfo]:
    funcs: dict[str, _ApiFunctionInfo] = {}
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        all_arg_nodes = [
            *node.args.posonlyargs,
            *node.args.args,
            *node.args.kwonlyargs,
        ]
        pos_args = [a.arg for a in node.args.posonlyargs] + [a.arg for a in node.args.args]
        kw_args = [a.arg for a in node.args.kwonlyargs]
        params = pos_args + kw_args
        param_types = {
            arg.arg: ast.unparse(arg.annotation)
            for arg in all_arg_nodes
            if arg.annotation is not None
        }
        defaults: dict[str, str] = {}
        offset = len(pos_args) - len(node.args.defaults)
        for idx, default_node in enumerate(node.args.defaults):
            defaults[pos_args[offset + idx]] = ast.unparse(default_node)
        for arg, kw_default in zip(node.args.kwonlyargs, node.args.kw_defaults, strict=True):
            if kw_default is not None:
                defaults[arg.arg] = ast.unparse(kw_default)
        returns = ast.unparse(node.returns) if node.returns is not None else None
        funcs[node.name] = _ApiFunctionInfo(
            params=params,
            param_types=param_types,
            defaults=defaults,
            returns=returns,
            has_varargs=node.args.vararg is not None,
            has_kwargs=node.args.kwarg is not None,
        )
    return funcs


def _extract_dataclass_fields(tree: ast.Module) -> dict[str, list[str]]:
    classes: dict[str, list[str]] = {}
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        fields: list[str] = []
        for stmt in node.body:
            if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                ann = ast.unparse(stmt.annotation)
                if not ann.startswith("ClassVar"):
                    fields.append(stmt.target.id)
        classes[node.name] = fields
    return classes


def _cf_finding(rel_path: str | Path, rule_id: str, target: str, message: str) -> GateFinding:
    return GateFinding(fingerprint=make_finding_key(rel_path, rule_id, target), message=message)


def _check_public_symbol_reassignment(
    tree: ast.Module,
    mod_rel: Path,
    protected_names: set[str],
) -> list[GateFinding]:
    seen_defs: set[str] = set()
    findings: list[GateFinding] = []
    api_rel = f"{mod_rel.as_posix()}/api.py"
    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if stmt.name in protected_names:
                if stmt.name in seen_defs:
                    findings.append(
                        _cf_finding(
                            api_rel,
                            "DUPLICATE_SYMBOL",
                            stmt.name,
                            f"{mod_rel}/api.py:{stmt.lineno}: "
                            f"duplicate definition of '{stmt.name}'",
                        )
                    )
                seen_defs.add(stmt.name)
        elif isinstance(stmt, ast.Assign):
            for tgt in stmt.targets:
                if isinstance(tgt, ast.Name) and tgt.id in protected_names:
                    findings.append(
                        _cf_finding(
                            api_rel,
                            "REASSIGNED_SYMBOL",
                            tgt.id,
                            f"{mod_rel}/api.py:{stmt.lineno}: "
                            f"reassignment of public symbol '{tgt.id}'",
                        )
                    )
        elif isinstance(stmt, (ast.AnnAssign, ast.AugAssign)):
            if isinstance(stmt.target, ast.Name) and stmt.target.id in protected_names:
                findings.append(
                    _cf_finding(
                        api_rel,
                        "REASSIGNED_SYMBOL",
                        stmt.target.id,
                        f"{mod_rel}/api.py:{stmt.lineno}: "
                        f"reassignment of public symbol '{stmt.target.id}'",
                    )
                )
    return findings


def _verify_single_api_function(
    mod_rel: Path,
    mod_name: str,
    fn_name: str,
    fn_spec: dict[str, object],
    info: _ApiFunctionInfo,
) -> list[GateFinding]:
    findings: list[GateFinding] = []
    api_rel = f"{mod_rel.as_posix()}/api.py"
    contract_rel = f"contracts/{mod_name}.md"
    if info.has_varargs or info.has_kwargs:
        findings.append(
            _cf_finding(
                api_rel,
                "FORBIDDEN_VARARGS",
                fn_name,
                f"{mod_rel}/api.py:{fn_name}: *args/**kwargs forbidden on contracted public API",
            )
        )
    if info.params != fn_spec.get("params"):
        findings.append(
            _cf_finding(
                api_rel,
                "PARAM_MISMATCH",
                fn_name,
                f"{mod_rel}/api.py:{fn_name}: params {info.params} "
                f"!= contract {fn_spec.get('params')}",
            )
        )
    expected_types = fn_spec.get("param_types")
    if not isinstance(expected_types, dict):
        findings.append(
            _cf_finding(
                contract_rel,
                "MISSING_PARAM_TYPES",
                fn_name,
                f"contracts/{mod_name}.md:{fn_name}: missing required 'param_types' dict",
            )
        )
    elif info.param_types != expected_types:
        findings.append(
            _cf_finding(
                api_rel,
                "PARAM_TYPE_MISMATCH",
                fn_name,
                f"{mod_rel}/api.py:{fn_name}: param_types {info.param_types} "
                f"!= contract {expected_types}",
            )
        )
    if info.defaults != fn_spec.get("defaults", {}):
        findings.append(
            _cf_finding(
                api_rel,
                "DEFAULT_MISMATCH",
                fn_name,
                f"{mod_rel}/api.py:{fn_name}: defaults {info.defaults} "
                f"!= contract {fn_spec.get('defaults', {})}",
            )
        )
    expected_ret = fn_spec.get("returns")
    if expected_ret is not None and info.returns != expected_ret:
        findings.append(
            _cf_finding(
                api_rel,
                "RETURN_TYPE_MISMATCH",
                fn_name,
                f"{mod_rel}/api.py:{fn_name}: return type '{info.returns}' "
                f"!= contract '{expected_ret}'",
            )
        )
    return findings


def _verify_api_functions(
    mod_rel: Path,
    mod_name: str,
    tree: ast.Module,
    spec: dict[str, object],
) -> list[GateFinding]:
    spec_funcs = spec.get("functions")
    if not isinstance(spec_funcs, dict) or not spec_funcs:
        return [
            _cf_finding(
                f"contracts/{mod_name}.md",
                "MISSING_FUNCTIONS",
                mod_name,
                f"contracts/{mod_name}.md: contract-spec.functions must be non-empty",
            )
        ]
    actual_funcs = _extract_api_functions(tree)
    api_rel = f"{mod_rel.as_posix()}/api.py"
    findings: list[GateFinding] = []
    for fn_name, fn_spec in spec_funcs.items():
        if fn_name not in actual_funcs:
            findings.append(
                _cf_finding(
                    api_rel,
                    "MISSING_FUNCTION",
                    fn_name,
                    f"{mod_rel}/api.py: missing contracted function '{fn_name}'",
                )
            )
            continue
        if isinstance(fn_spec, dict):
            findings.extend(
                _verify_single_api_function(
                    mod_rel, mod_name, fn_name, fn_spec, actual_funcs[fn_name]
                )
            )
    return findings


def _verify_api_dataclasses(
    mod_rel: Path,
    tree: ast.Module,
    spec: dict[str, object],
    shared_types_file: Path,
) -> list[GateFinding]:
    spec_dc = spec.get("dataclasses")
    if not isinstance(spec_dc, dict):
        return []
    actual_dc = _extract_dataclass_fields(tree)
    if shared_types_file.exists():
        shared_text = read_utf8_text(shared_types_file)
        if shared_text is not None:
            shared_tree = ast.parse(shared_text, filename=str(shared_types_file))
            for cls_name, fields in _extract_dataclass_fields(shared_tree).items():
                actual_dc.setdefault(cls_name, fields)
    api_rel = f"{mod_rel.as_posix()}/api.py"
    findings: list[GateFinding] = []
    for cls_name, expected_fields in spec_dc.items():
        if cls_name not in actual_dc:
            findings.append(
                _cf_finding(
                    api_rel,
                    "MISSING_DATACLASS",
                    cls_name,
                    f"{mod_rel}/api.py (and shared/types.py): missing contracted dataclass "
                    f"'{cls_name}'",
                )
            )
        elif actual_dc[cls_name] != expected_fields:
            findings.append(
                _cf_finding(
                    api_rel,
                    "FIELD_MISMATCH",
                    cls_name,
                    f"{mod_rel}/api.py:{cls_name}: fields {actual_dc[cls_name]} "
                    f"!= contract {expected_fields}",
                )
            )
    return findings


def _parse_contract_spec(contract_file: Path) -> dict[str, object] | None:
    text = read_utf8_text(contract_file)
    if text is None:
        return None
    match = _JSON_BLOCK_RE.search(text)
    if not match:
        return None
    data = json.loads(match.group(1))
    return data if isinstance(data, dict) else None


def _extract_shared_error_names(shared_errors_file: Path) -> set[str] | None:
    if not shared_errors_file.exists():
        return None
    text = read_utf8_text(shared_errors_file)
    if text is None:
        return None
    tree = ast.parse(text, filename=str(shared_errors_file))
    return {node.name for node in tree.body if isinstance(node, ast.ClassDef)}


def _verify_contract_metadata(
    contract_file: Path,
    spec: dict[str, object],
    shared_errors_file: Path,
) -> list[GateFinding]:
    findings: list[GateFinding] = []
    contract_rel = f"contracts/{contract_file.name}"
    version = spec.get("version")
    if not isinstance(version, str) or not _SEMVER_RE.match(version):
        findings.append(
            _cf_finding(
                contract_rel,
                "INVALID_VERSION",
                contract_file.stem,
                f"contracts/{contract_file.name}: contract-spec.version must be SemVer 'X.Y.Z', "
                f"got {version!r}",
            )
        )
    spec_errors = spec.get("errors")
    if not isinstance(spec_errors, list) or not all(isinstance(e, str) for e in spec_errors):
        findings.append(
            _cf_finding(
                contract_rel,
                "INVALID_ERRORS",
                contract_file.stem,
                f"contracts/{contract_file.name}: contract-spec.errors must be a list of "
                f"error names",
            )
        )
        return findings
    known_errors = _extract_shared_error_names(shared_errors_file)
    if known_errors is not None:
        unknown = sorted(e for e in spec_errors if e not in known_errors)
        for err_name in unknown:
            findings.append(
                _cf_finding(
                    contract_rel,
                    "UNKNOWN_ERROR",
                    err_name,
                    f"contracts/{contract_file.name}: unknown contract-spec.errors '{err_name}' "
                    f"(not defined in shared/errors.py)",
                )
            )
    return findings


def _verify_contract_api_file(
    mod_rel: Path,
    mod_name: str,
    api_file: Path,
    shared_types_file: Path,
    spec: dict[str, object],
    protected: set[str],
) -> list[GateFinding]:
    api_text = read_utf8_text(api_file)
    if api_text is None:
        return []
    api_tree = ast.parse(api_text, filename=str(api_file))
    findings: list[GateFinding] = []
    findings.extend(_verify_api_functions(mod_rel, mod_name, api_tree, spec))
    findings.extend(_verify_api_dataclasses(mod_rel, api_tree, spec, shared_types_file))
    findings.extend(_check_public_symbol_reassignment(api_tree, mod_rel, protected))
    return findings


def _verify_contract_test_file(repo_root: Path, test_file: Path) -> list[GateFinding]:
    test_text = read_utf8_text(test_file)
    if test_text is None:
        return []
    test_tree = ast.parse(test_text, filename=str(test_file))
    test_fns = [
        n.name for n in test_tree.body
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")
    ]
    if not test_fns:
        rel = test_file.relative_to(repo_root)
        return [
            _cf_finding(
                rel,
                "EMPTY_CONTRACT_TEST",
                test_file.name,
                f"{rel}: contains 0 test_* functions",
            )
        ]
    return []


def _verify_single_contract(
    repo_root: Path,
    pkg_root: Path,
    contract_file: Path,
) -> list[GateFinding]:
    if read_utf8_text(contract_file) is None:
        return []
    mod_name = contract_file.stem
    contract_rel = f"contracts/{contract_file.name}"
    spec = _parse_contract_spec(contract_file)
    if spec is None:
        return [
            _cf_finding(
                contract_rel,
                "MISSING_CONTRACT_SPEC",
                mod_name,
                f"contracts/{contract_file.name}: missing JSON contract-spec block",
            )
        ]

    mod_dir = pkg_root / "modules" / mod_name
    mod_rel = mod_dir.relative_to(repo_root)
    init_file = mod_dir / "__init__.py"
    api_file = mod_dir / "api.py"
    test_file = repo_root / "tests" / "contracts" / f"test_{mod_name}_contract.py"

    findings = _verify_contract_metadata(
        contract_file, spec, pkg_root / "shared" / "errors.py"
    )
    missing_files: list[GateFinding] = []
    if not api_file.exists():
        missing_files.append(
            _cf_finding(
                contract_rel,
                "MISSING_API",
                mod_name,
                f"contracts/{contract_file.name}: missing {mod_rel}/api.py",
            )
        )
    if not test_file.exists():
        missing_files.append(
            _cf_finding(
                contract_rel,
                "MISSING_CONTRACT_TEST",
                mod_name,
                f"contracts/{contract_file.name}: missing {test_file.relative_to(repo_root)}",
            )
        )
    if missing_files:
        findings.extend(missing_files)
        return findings

    expected_exports = spec.get("exports")
    actual_all = _extract_dunder_all(init_file) if init_file.exists() else None
    if not isinstance(expected_exports, list) or not expected_exports:
        findings.append(
            _cf_finding(
                contract_rel,
                "INVALID_EXPORTS",
                mod_name,
                f"contracts/{contract_file.name}: contract-spec.exports must be non-empty",
            )
        )
    elif actual_all != set(expected_exports):
        findings.append(
            _cf_finding(
                f"{mod_rel.as_posix()}/__init__.py",
                "EXPORT_MISMATCH",
                mod_name,
                f"{mod_rel}/__init__.py: __all__ {sorted(actual_all or set())} "
                f"!= contract exports {sorted(expected_exports)}",
            )
        )

    protected = set(expected_exports) if isinstance(expected_exports, list) else set()
    findings.extend(
        _verify_contract_api_file(
            mod_rel, mod_name, api_file, pkg_root / "shared" / "types.py", spec, protected
        )
    )
    findings.extend(_verify_contract_test_file(repo_root, test_file))
    return findings


def _check_uncontracted_modules(
    repo_root: Path,
    contracts_root: Path,
    modules_root: Path,
) -> list[GateFinding]:
    if not modules_root.exists():
        return []
    findings: list[GateFinding] = []
    for mod_dir in sorted(modules_root.iterdir()):
        if not mod_dir.is_dir() or mod_dir.name == "__pycache__" or not dir_has_py_files(mod_dir):
            continue
        rel = mod_dir.relative_to(repo_root)
        if mod_dir.name.startswith("_"):
            findings.append(
                _cf_finding(
                    rel,
                    "UNDERSCORE_MODULE",
                    mod_dir.name,
                    f"{rel}: underscore module package forbidden (no contract bypass)",
                )
            )
        elif not (contracts_root / f"{mod_dir.name}.md").exists():
            findings.append(
                _cf_finding(
                    rel,
                    "MISSING_CONTRACT",
                    mod_dir.name,
                    f"{rel}: missing contracts/{mod_dir.name}.md",
                )
            )
    return findings


def check_contract_spec_alignment_findings(repo_root: Path) -> list[GateFinding]:
    pkg_root = find_package_root(repo_root)
    if pkg_root is None:
        return [
            _cf_finding(
                "src", "MISSING_PACKAGE", "src", "cannot determine single package under src/"
            )
        ]
    contracts_root = repo_root / "contracts"
    findings: list[GateFinding] = []
    if contracts_root.exists():
        for cf in sorted(contracts_root.glob("*.md")):
            if cf.name == "README.md" or cf.name.startswith("_"):
                continue
            findings.extend(_verify_single_contract(repo_root, pkg_root, cf))
    findings.extend(_check_uncontracted_modules(repo_root, contracts_root, pkg_root / "modules"))
    return findings


def check_contract_spec_alignment(repo_root: Path) -> list[str]:
    return [f.message for f in check_contract_spec_alignment_findings(repo_root)]


def _expr_has_marker(expr: ast.AST, marker: str) -> bool:
    for node in ast.walk(expr):
        if isinstance(node, ast.Attribute) and node.attr == marker:
            if isinstance(node.value, ast.Attribute) and node.value.attr == "mark":
                return True
    return False


def _file_has_pytestmark(tree: ast.Module, marker: str) -> bool:
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            if any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in stmt.targets):
                if _expr_has_marker(stmt.value, marker):
                    return True
        elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
            if isinstance(stmt.target, ast.Name) and stmt.target.id == "pytestmark":
                if _expr_has_marker(stmt.value, marker):
                    return True
    return False


def _check_function_markers(tree: ast.Module, rel: Path, marker: str) -> list[str]:
    if _file_has_pytestmark(tree, marker):
        return []
    violations: list[str] = []
    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)) and stmt.name.startswith(
            "test_"
        ):
            if not any(_expr_has_marker(dec, marker) for dec in stmt.decorator_list):
                violations.append(
                    f"{rel}:{stmt.lineno}: '{stmt.name}' missing '@pytest.mark.{marker}'"
                )
        elif isinstance(stmt, ast.ClassDef) and stmt.name.startswith("Test"):
            class_marked = any(_expr_has_marker(dec, marker) for dec in stmt.decorator_list)
            if class_marked:
                continue
            for item in stmt.body:
                if isinstance(
                    item, (ast.FunctionDef, ast.AsyncFunctionDef)
                ) and item.name.startswith("test_"):
                    if not any(_expr_has_marker(dec, marker) for dec in item.decorator_list):
                        violations.append(
                            f"{rel}:{item.lineno}: '{stmt.name}.{item.name}' "
                            f"missing '@pytest.mark.{marker}'"
                        )
    return violations


def _inspect_test_weakening(tree: ast.Module, rel: Path, allow_skip: bool) -> list[str]:
    violations: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "raises" and node.args:
                arg0 = node.args[0]
                if isinstance(arg0, ast.Name) and arg0.id in {"Exception", "BaseException"}:
                    violations.append(f"{rel}:{node.lineno}: broad pytest.raises({arg0.id})")
            if not allow_skip and node.func.attr in {"skip", "importorskip"}:
                violations.append(f"{rel}:{node.lineno}: unauthorized pytest.{node.func.attr}()")
        if not allow_skip and isinstance(node, ast.Attribute):
            if node.attr in {"skip", "skipif", "xfail"}:
                if isinstance(node.value, ast.Attribute) and node.value.attr == "mark":
                    violations.append(f"{rel}:{node.lineno}: unauthorized pytest.mark.{node.attr}")
    return violations


def _inspect_conftest_files(repo_root: Path) -> list[str]:
    violations: list[str] = []
    for path in sorted(repo_root.rglob("conftest.py")):
        if is_skipped_rel_path(path, repo_root):
            continue
        rel = path.relative_to(repo_root)
        text = read_utf8_text(path)
        if text is None:
            continue
        tree = ast.parse(text, filename=str(path))
        for stmt in tree.body:
            if isinstance(stmt, ast.Assign):
                if any(isinstance(t, ast.Name) and t.id == "pytest_plugins" for t in stmt.targets):
                    violations.append(f"{rel}:{stmt.lineno}: pytest_plugins is forbidden")
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if stmt.name.startswith("pytest_") and stmt.name not in _ALLOWED_CONFTEST_HOOKS:
                    allowed = sorted(_ALLOWED_CONFTEST_HOOKS)
                    violations.append(
                        f"{rel}:{stmt.lineno}: hook '{stmt.name}' is not in allowed "
                        f"conftest hooks {allowed}"
                    )
    return violations


def check_test_integrity(repo_root: Path) -> list[str]:
    marker_dirs: list[tuple[Path, str, bool]] = [
        (repo_root / "tests" / "unit", "unit", False),
        (repo_root / "tests" / "contracts", "contract", False),
        (repo_root / "tests" / "integration", "integration", False),
        (repo_root / "tests" / "system" / "sil", "sil", False),
        (repo_root / "tests" / "system" / "hil", "hil", True),
    ]
    violations = _inspect_conftest_files(repo_root)
    for folder, marker, allow_skip in marker_dirs:
        if not folder.exists():
            continue
        for py_file in sorted(folder.rglob("*.py")):
            if "__pycache__" in py_file.parts:
                continue
            rel = py_file.relative_to(repo_root)
            text = read_utf8_text(py_file)
            if text is None:
                continue
            tree = ast.parse(text, filename=str(py_file))
            violations.extend(_inspect_test_weakening(tree, rel, allow_skip))
            if py_file.name.startswith("test_"):
                violations.extend(_check_function_markers(tree, rel, marker))
    return violations
