from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ALLOWED_LAYERS = frozenset({"apps", "modules", "adapters", "shared"})
SKIP_DIRS = frozenset(
    {
        ".venv",
        ".git",
        ".worktrees",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "__pycache__",
    }
)
FORBIDDEN_IO_MODULES = frozenset(
    {
        "aiohttp",
        "boto3",
        "ftplib",
        "http",
        "httpx",
        "psycopg",
        "psycopg2",
        "pymysql",
        "redis",
        "requests",
        "smtplib",
        "socket",
        "sqlite3",
        "ssl",
        "subprocess",
        "urllib",
    }
)
FORBIDDEN_PATH_IO_METHODS = frozenset(
    {"open", "read_bytes", "read_text", "write_bytes", "write_text"}
)
FORBIDDEN_NOQA_CODES = frozenset({"C901", "PLR0912", "PLR0913", "PLR0915", "S110"})
MAX_SRC_FILE_LINES = 300
_NOQA_RE = re.compile(r"#\s*noqa(?::\s*([A-Z0-9,\s]+))?", re.IGNORECASE)
_JSON_BLOCK_RE = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL)
_NUMBERED_SPLIT_RE = re.compile(
    r"(?:(?:^|_)(?:part|chunk|split|segment|slice|helper|utils?)_?\d+|_\d+)$",
    re.IGNORECASE,
)


def find_package_root(repo_root: Path) -> Path | None:
    """Locate the single top-level package directory under src/ (e.g. src/app_harness/)."""
    src_root = repo_root / "src"
    if not src_root.exists():
        return None
    dirs = [
        d for d in sorted(src_root.iterdir())
        if d.is_dir() and d.name != "__pycache__" and not d.name.endswith(".egg-info")
    ]
    return dirs[0] if len(dirs) == 1 else None


def iter_layer_py_files(repo_root: Path, layer: str) -> list[Path]:
    pkg_root = find_package_root(repo_root)
    if pkg_root is None:
        return []
    target = pkg_root / layer
    if not target.exists():
        return []
    return sorted(p for p in target.rglob("*.py") if "__pycache__" not in p.parts)


def iter_all_src_py_files(repo_root: Path) -> list[Path]:
    src_root = repo_root / "src"
    if not src_root.exists():
        return []
    return sorted(p for p in src_root.rglob("*.py") if "__pycache__" not in p.parts)


def _strip_pkg_prefix(target: str, pkg_name: str) -> str:
    cleaned = target.removeprefix("src.")
    if cleaned == pkg_name:
        return ""
    prefix = f"{pkg_name}."
    return cleaned.removeprefix(prefix) if cleaned.startswith(prefix) else cleaned


def _resolve_import_from(
    node: ast.ImportFrom,
    pkg_parts: list[str],
) -> list[tuple[str, int]]:
    results: list[tuple[str, int]] = []
    if node.level > 0:
        up = node.level - 1
        base_parts = pkg_parts[:-up] if up > 0 else list(pkg_parts)
        prefix = ".".join(base_parts)
        base_mod = (
            f"{prefix}.{node.module}"
            if (prefix and node.module)
            else (prefix or node.module or "")
        )
    else:
        base_mod = (node.module or "").removeprefix("src.")

    for alias in node.names:
        if alias.name == "*":
            if base_mod:
                results.append((base_mod, node.lineno))
        elif base_mod:
            results.append((f"{base_mod}.{alias.name}", node.lineno))
        else:
            results.append((alias.name.removeprefix("src."), node.lineno))
    return results


def resolve_imports(file_path: Path, src_root: Path, pkg_name: str) -> list[tuple[str, int]]:
    """Return normalized (layer_or_external_module_path, lineno) pairs."""
    tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
    pkg_parts = list(file_path.relative_to(src_root).parts[:-1])
    raw: list[tuple[str, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                raw.append((alias.name.removeprefix("src."), node.lineno))
        elif isinstance(node, ast.ImportFrom):
            raw.extend(_resolve_import_from(node, pkg_parts))
    return [(_strip_pkg_prefix(target, pkg_name), ln) for target, ln in raw]


def _check_modules_dir_packages(modules_root: Path, repo_root: Path) -> list[str]:
    if not modules_root.exists():
        return []
    violations: list[str] = []
    for entry in sorted(modules_root.iterdir()):
        if entry.name in {"__pycache__", "__init__.py"}:
            continue
        rel = entry.relative_to(repo_root)
        if not entry.is_dir():
            violations.append(f"{rel}: loose file forbidden (use package directory)")
        elif not (entry / "__init__.py").exists():
            violations.append(f"{rel}: missing __init__.py")
    return violations


def check_src_layout_allowlist(repo_root: Path) -> list[str]:
    src_root = repo_root / "src"
    if not src_root.exists():
        return ["missing src/ directory"]
    top_entries = [
        e for e in sorted(src_root.iterdir())
        if e.name != "__pycache__" and not e.name.endswith(".egg-info")
    ]
    pkg_dirs = [e for e in top_entries if e.is_dir()]
    violations: list[str] = []
    for file_entry in [e for e in top_entries if not e.is_dir()]:
        violations.append(f"src/{file_entry.name}: loose top-level file under src/ is forbidden")
    if len(pkg_dirs) != 1:
        names = [d.name for d in pkg_dirs]
        violations.append(
            f"src/ must contain exactly 1 package directory (e.g. src/<project>/), found {names}"
        )
        return violations

    pkg_root = pkg_dirs[0]
    if not (pkg_root / "__init__.py").exists():
        violations.append(f"src/{pkg_root.name}/__init__.py: missing package __init__.py")
    for entry in sorted(pkg_root.iterdir()):
        if entry.name in {"__pycache__", "__init__.py"}:
            continue
        if not entry.is_dir() or entry.name not in ALLOWED_LAYERS:
            allowed = sorted(ALLOWED_LAYERS)
            violations.append(
                f"src/{pkg_root.name}/{entry.name}: not in allowed layers {allowed}"
            )
    violations.extend(_check_modules_dir_packages(pkg_root / "modules", repo_root))
    if not iter_all_src_py_files(repo_root):
        violations.append("src/ contains zero Python files (possible wrong working directory)")
    return violations


def check_layer_boundaries(repo_root: Path) -> list[str]:
    pkg_root = find_package_root(repo_root)
    if pkg_root is None:
        return ["cannot determine single package under src/"]
    src_root = repo_root / "src"
    rules: dict[str, tuple[str, ...]] = {
        "modules": ("apps", "adapters"),
        "adapters": ("apps", "modules"),
        "shared": ("apps", "modules", "adapters"),
    }
    violations: list[str] = []
    for layer, forbidden in rules.items():
        for file_path in iter_layer_py_files(repo_root, layer):
            for target, lineno in resolve_imports(file_path, src_root, pkg_root.name):
                root_pkg = target.split(".")[0] if target else ""
                if root_pkg in forbidden:
                    violations.append(
                        f"{file_path.relative_to(repo_root)}:{lineno}: "
                        f"forbidden {layer}->{root_pkg} import '{target}'"
                    )
    return violations


def check_no_private_module_imports(repo_root: Path) -> list[str]:
    pkg_root = find_package_root(repo_root)
    if pkg_root is None:
        return ["cannot determine single package under src/"]
    src_root = repo_root / "src"
    violations: list[str] = []
    for layer in ("apps", "modules", "adapters", "shared"):
        for file_path in iter_layer_py_files(repo_root, layer):
            current_mod: str | None = None
            if layer == "modules":
                rel_parts = file_path.relative_to(pkg_root / "modules").parts
                current_mod = rel_parts[0] if len(rel_parts) >= 2 else None
            for target, lineno in resolve_imports(file_path, src_root, pkg_root.name):
                tokens = target.split(".")
                if len(tokens) < 3 or tokens[0] != "modules":
                    continue
                if tokens[1] == current_mod:
                    continue
                if any(tok.startswith("_") for tok in tokens[2:]):
                    violations.append(
                        f"{file_path.relative_to(repo_root)}:{lineno}: "
                        f"forbidden private module import '{target}'"
                    )
    return violations


def _find_cycles(graph: dict[str, set[str]]) -> list[str]:
    visited: set[str] = set()
    stack: list[str] = []
    cycles: list[str] = []

    def dfs(node: str) -> None:
        visited.add(node)
        stack.append(node)
        for nxt in sorted(graph[node]):
            if nxt in stack:
                idx = stack.index(nxt)
                cycles.append(" -> ".join([*stack[idx:], nxt]))
            elif nxt not in visited:
                dfs(nxt)
        stack.pop()

    for node in sorted(graph):
        if node not in visited:
            dfs(node)
    return cycles


def check_no_module_cycles(repo_root: Path) -> list[str]:
    pkg_root = find_package_root(repo_root)
    if pkg_root is None:
        return []
    modules_root = pkg_root / "modules"
    if not modules_root.exists():
        return []
    src_root = repo_root / "src"
    graph: dict[str, set[str]] = {
        d.name: set()
        for d in sorted(modules_root.iterdir())
        if d.is_dir() and not d.name.startswith("_")
    }
    for file_path in iter_layer_py_files(repo_root, "modules"):
        parts = file_path.relative_to(modules_root).parts
        if len(parts) < 2 or parts[0] not in graph:
            continue
        current = parts[0]
        for target, _ in resolve_imports(file_path, src_root, pkg_root.name):
            tokens = target.split(".")
            if len(tokens) >= 2 and tokens[0] == "modules":
                peer = tokens[1]
                if peer in graph and peer != current:
                    graph[current].add(peer)
    return _find_cycles(graph)


def _inspect_env_and_io_node(node: ast.AST, rel: Path) -> str | None:
    if isinstance(node, ast.Attribute) and node.attr in {"environ", "getenv"}:
        if isinstance(node.value, ast.Name) and node.value.id == "os":
            return f"{rel}:{node.lineno}: direct os.{node.attr} access"
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id == "open":
            return f"{rel}:{node.lineno}: direct open() file I/O forbidden"
        if isinstance(node.func, ast.Attribute) and node.func.attr in FORBIDDEN_PATH_IO_METHODS:
            return f"{rel}:{node.lineno}: direct .{node.func.attr}() file I/O forbidden"
    return None


def check_no_direct_env_or_io_in_pure_layers(repo_root: Path) -> list[str]:
    pkg_root = find_package_root(repo_root)
    if pkg_root is None:
        return []
    src_root = repo_root / "src"
    violations: list[str] = []
    for layer in ("modules", "shared"):
        for file_path in iter_layer_py_files(repo_root, layer):
            rel = file_path.relative_to(repo_root)
            for target, lineno in resolve_imports(file_path, src_root, pkg_root.name):
                parts = target.split(".")
                if parts and parts[0] in FORBIDDEN_IO_MODULES:
                    violations.append(f"{rel}:{lineno}: forbidden I/O import '{target}'")
                if target in {"os.environ", "os.getenv"}:
                    violations.append(f"{rel}:{lineno}: forbidden env import '{target}'")
            tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
            for node in ast.walk(tree):
                issue = _inspect_env_and_io_node(node, rel)
                if issue:
                    violations.append(issue)
    return violations


def _is_broad_exception_type(exc_type: ast.expr | None) -> bool:
    if exc_type is None:
        return True
    if isinstance(exc_type, ast.Name):
        return exc_type.id in {"Exception", "BaseException"}
    if isinstance(exc_type, ast.Tuple):
        return any(_is_broad_exception_type(elt) for elt in exc_type.elts)
    return False


def _handler_raises(handler: ast.ExceptHandler) -> bool:
    return any(isinstance(node, ast.Raise) for node in ast.walk(handler))


def _check_noqa_lines(file_path: Path, rel: Path) -> list[str]:
    violations: list[str] = []
    for lineno, line in enumerate(file_path.read_text(encoding="utf-8").splitlines(), start=1):
        match = _NOQA_RE.search(line)
        if not match:
            continue
        raw_codes = match.group(1)
        if raw_codes is None:
            violations.append(f"{rel}:{lineno}: blanket '# noqa' is forbidden")
            continue
        codes = {c.strip().upper() for c in raw_codes.split(",") if c.strip()}
        blocked = sorted(codes & FORBIDDEN_NOQA_CODES)
        if blocked:
            violations.append(f"{rel}:{lineno}: forbidden '# noqa' for {blocked}")
    return violations


def check_no_silent_except_or_noqa_bypass(repo_root: Path) -> list[str]:
    violations: list[str] = []
    for file_path in iter_all_src_py_files(repo_root):
        rel = file_path.relative_to(repo_root)
        violations.extend(_check_noqa_lines(file_path, rel))
        tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                if _is_broad_exception_type(node.type) and not _handler_raises(node):
                    violations.append(
                        f"{rel}:{node.lineno}: broad except without re-raise (silent fallback)"
                    )
            elif isinstance(node, ast.Call):
                is_suppress = (
                    isinstance(node.func, ast.Name) and node.func.id == "suppress"
                ) or (
                    isinstance(node.func, ast.Attribute) and node.func.attr == "suppress"
                )
                if is_suppress:
                    violations.append(f"{rel}:{node.lineno}: contextlib.suppress is forbidden")
    return violations


def _extract_dunder_all(init_file: Path) -> set[str] | None:
    tree = ast.parse(init_file.read_text(encoding="utf-8"), filename=str(init_file))
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            if isinstance(node.value, (ast.List, ast.Tuple, ast.Set)):
                names: set[str] = set()
                for elt in node.value.elts:
                    if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                        names.add(elt.value)
                return names
    return None


def _extract_api_functions(api_file: Path) -> dict[str, tuple[list[str], dict[str, str]]]:
    tree = ast.parse(api_file.read_text(encoding="utf-8"), filename=str(api_file))
    funcs: dict[str, tuple[list[str], dict[str, str]]] = {}
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        pos_args = [a.arg for a in node.args.posonlyargs] + [a.arg for a in node.args.args]
        kw_args = [a.arg for a in node.args.kwonlyargs]
        params = pos_args + kw_args
        defaults: dict[str, str] = {}
        offset = len(pos_args) - len(node.args.defaults)
        for idx, default_node in enumerate(node.args.defaults):
            defaults[pos_args[offset + idx]] = ast.unparse(default_node)
        for arg, kw_default in zip(node.args.kwonlyargs, node.args.kw_defaults, strict=True):
            if kw_default is not None:
                defaults[arg.arg] = ast.unparse(kw_default)
        funcs[node.name] = (params, defaults)
    return funcs


def _parse_contract_spec(contract_file: Path) -> dict[str, object] | None:
    match = _JSON_BLOCK_RE.search(contract_file.read_text(encoding="utf-8"))
    if not match:
        return None
    data = json.loads(match.group(1))
    return data if isinstance(data, dict) else None


def _verify_api_functions(
    mod_rel: Path,
    mod_name: str,
    api_file: Path,
    spec: dict[str, object],
) -> list[str]:
    spec_funcs = spec.get("functions")
    if not isinstance(spec_funcs, dict) or not spec_funcs:
        return [f"contracts/{mod_name}.md: contract-spec.functions must be non-empty"]
    actual_funcs = _extract_api_functions(api_file)
    violations: list[str] = []
    for fn_name, fn_spec in spec_funcs.items():
        if fn_name not in actual_funcs:
            violations.append(f"{mod_rel}/api.py: missing contracted function '{fn_name}'")
            continue
        if not isinstance(fn_spec, dict):
            continue
        actual_params, actual_defaults = actual_funcs[fn_name]
        if actual_params != fn_spec.get("params"):
            violations.append(
                f"{mod_rel}/api.py:{fn_name}: params {actual_params} "
                f"!= contract {fn_spec.get('params')}"
            )
        expected_defaults = fn_spec.get("defaults", {})
        if actual_defaults != expected_defaults:
            violations.append(
                f"{mod_rel}/api.py:{fn_name}: defaults {actual_defaults} "
                f"!= contract {expected_defaults}"
            )
    return violations


def _verify_single_contract(repo_root: Path, pkg_root: Path, contract_file: Path) -> list[str]:
    mod_name = contract_file.stem
    violations: list[str] = []
    spec = _parse_contract_spec(contract_file)
    if spec is None:
        return [f"contracts/{contract_file.name}: missing JSON contract-spec block"]

    mod_dir = pkg_root / "modules" / mod_name
    mod_rel = mod_dir.relative_to(repo_root)
    init_file = mod_dir / "__init__.py"
    api_file = mod_dir / "api.py"
    test_file = repo_root / "tests" / "contracts" / f"test_{mod_name}_contract.py"

    if not api_file.exists():
        violations.append(f"contracts/{contract_file.name}: missing {mod_rel}/api.py")
    if not test_file.exists():
        violations.append(
            f"contracts/{contract_file.name}: missing {test_file.relative_to(repo_root)}"
        )
    if violations:
        return violations

    expected_exports = spec.get("exports")
    actual_all = _extract_dunder_all(init_file) if init_file.exists() else None
    if not isinstance(expected_exports, list) or not expected_exports:
        violations.append(
            f"contracts/{contract_file.name}: contract-spec.exports must be non-empty"
        )
    elif actual_all != set(expected_exports):
        violations.append(
            f"{mod_rel}/__init__.py: __all__ {sorted(actual_all or set())} "
            f"!= contract exports {sorted(expected_exports)}"
        )

    violations.extend(_verify_api_functions(mod_rel, mod_name, api_file, spec))
    test_tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=str(test_file))
    test_fns = [
        n.name for n in test_tree.body
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")
    ]
    if not test_fns:
        violations.append(f"{test_file.relative_to(repo_root)}: contains 0 test_* functions")
    return violations


def check_contract_spec_alignment(repo_root: Path) -> list[str]:
    pkg_root = find_package_root(repo_root)
    if pkg_root is None:
        return ["cannot determine single package under src/"]
    contracts_root = repo_root / "contracts"
    modules_root = pkg_root / "modules"
    violations: list[str] = []
    if contracts_root.exists():
        for cf in sorted(contracts_root.glob("*.md")):
            if cf.name == "README.md" or cf.name.startswith("_"):
                continue
            violations.extend(_verify_single_contract(repo_root, pkg_root, cf))
    if modules_root.exists():
        for mod_dir in sorted(modules_root.iterdir()):
            if not mod_dir.is_dir() or mod_dir.name.startswith("_"):
                continue
            if not (contracts_root / f"{mod_dir.name}.md").exists():
                rel = mod_dir.relative_to(repo_root)
                violations.append(f"{rel}: missing contracts/{mod_dir.name}.md")
    return violations


def _has_required_marker(tree: ast.Module, marker: str) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr == marker:
            if isinstance(node.value, ast.Attribute) and node.value.attr == "mark":
                return True
    return False


def _inspect_test_weakening(tree: ast.Module, rel: Path, allow_skip: bool) -> list[str]:
    violations: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "raises" and node.args:
                arg0 = node.args[0]
                if isinstance(arg0, ast.Name) and arg0.id in {"Exception", "BaseException"}:
                    violations.append(f"{rel}:{node.lineno}: broad pytest.raises({arg0.id})")
            if not allow_skip and node.func.attr == "skip":
                violations.append(f"{rel}:{node.lineno}: unauthorized pytest.skip()")
        if not allow_skip and isinstance(node, ast.Attribute) and node.attr in {"skip", "xfail"}:
            if isinstance(node.value, ast.Attribute) and node.value.attr == "mark":
                violations.append(f"{rel}:{node.lineno}: unauthorized pytest.mark.{node.attr}")
    return violations


def check_test_integrity(repo_root: Path) -> list[str]:
    marker_dirs: list[tuple[Path, str, bool]] = [
        (repo_root / "tests" / "unit", "unit", False),
        (repo_root / "tests" / "contracts", "contract", False),
        (repo_root / "tests" / "integration", "integration", False),
        (repo_root / "tests" / "system" / "sil", "sil", False),
        (repo_root / "tests" / "system" / "hil", "hil", True),
    ]
    violations: list[str] = []
    for folder, marker, allow_skip in marker_dirs:
        if not folder.exists():
            continue
        for py_file in sorted(folder.rglob("*.py")):
            if "__pycache__" in py_file.parts:
                continue
            rel = py_file.relative_to(repo_root)
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            violations.extend(_inspect_test_weakening(tree, rel, allow_skip))
            if py_file.name.startswith("test_") and not _has_required_marker(tree, marker):
                violations.append(f"{rel}: missing required '@pytest.mark.{marker}' / pytestmark")
    return violations


def check_source_line_budget_and_split_names(repo_root: Path) -> list[str]:
    files = iter_all_src_py_files(repo_root)
    if not files:
        return ["src/ contains zero Python files"]
    violations: list[str] = []
    for file_path in files:
        rel = file_path.relative_to(repo_root)
        line_count = len(file_path.read_text(encoding="utf-8").splitlines())
        if line_count > MAX_SRC_FILE_LINES:
            violations.append(f"{rel}: {line_count} lines (limit: {MAX_SRC_FILE_LINES})")
        if file_path.stem != "__init__" and _NUMBERED_SPLIT_RE.search(file_path.stem):
            violations.append(
                f"{rel}: numbered split filename '{file_path.name}' is forbidden "
                f"(use meaningful responsibility names, not part_0/part_1 splitting)"
            )
    return violations


def _top_level_public_funcs(file_path: Path) -> list[tuple[str, int]]:
    tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
    return [
        (node.name, node.lineno)
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and not node.name.startswith("_")
    ]


def _collect_shared_func_names(repo_root: Path, pkg_root: Path) -> dict[str, Path]:
    shared_funcs: dict[str, Path] = {}
    shared_dir = pkg_root / "shared" / "funcs"
    if not shared_dir.exists():
        return shared_funcs
    for py_file in sorted(shared_dir.rglob("*.py")):
        if py_file.name == "__init__.py" or "__pycache__" in py_file.parts:
            continue
        for fn_name, _ in _top_level_public_funcs(py_file):
            shared_funcs[fn_name] = py_file.relative_to(repo_root)
    return shared_funcs


def check_no_duplicate_helper_functions(repo_root: Path) -> list[str]:
    pkg_root = find_package_root(repo_root)
    if pkg_root is None:
        return []
    shared_funcs = _collect_shared_func_names(repo_root, pkg_root)
    seen_in_modules: dict[str, tuple[str, Path]] = {}
    violations: list[str] = []
    modules_dir = pkg_root / "modules"
    if not modules_dir.exists():
        return violations
    for py_file in sorted(modules_dir.rglob("*.py")):
        if "_funcs" not in py_file.parts or py_file.name == "__init__.py":
            continue
        mod_name = py_file.relative_to(modules_dir).parts[0]
        rel = py_file.relative_to(repo_root)
        for fn_name, lineno in _top_level_public_funcs(py_file):
            if fn_name in shared_funcs:
                violations.append(
                    f"{rel}:{lineno}: duplicates shared function '{fn_name}' "
                    f"(already in {shared_funcs[fn_name]})"
                )
            elif fn_name in seen_in_modules and seen_in_modules[fn_name][0] != mod_name:
                prev_mod, prev_rel = seen_in_modules[fn_name]
                violations.append(
                    f"{rel}:{lineno}: helper '{fn_name}' duplicated across modules "
                    f"'{prev_mod}' ({prev_rel}) and '{mod_name}' -> promote to shared/funcs/"
                )
            else:
                seen_in_modules[fn_name] = (mod_name, rel)
    return violations


def check_no_utf8_bom(repo_root: Path) -> list[str]:
    bom = b"\xef\xbb\xbf"
    violations: list[str] = []
    for suffix in ("*.py", "*.md", "*.toml", "*.yml", "*.yaml"):
        for path in sorted(repo_root.rglob(suffix)):
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.read_bytes().startswith(bom):
                violations.append(f"{path.relative_to(repo_root)}: contains UTF-8 BOM")
    return violations
