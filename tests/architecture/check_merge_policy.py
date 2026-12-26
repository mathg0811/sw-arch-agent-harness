from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import PurePosixPath

PROTECTED_EXACT = frozenset({"AGENTS.md", "pyproject.toml"})
PROTECTED_PREFIXES = (
    ".agents/",
    ".github/",
    "contracts/",
    "docs/adr/",
    "tests/architecture/",
    "tests/contracts/",
)


def is_protected_path(raw_path: str) -> bool:
    """Return True if a repo-relative path requires human review/merge per ADR-0003."""
    normalized = raw_path.replace("\\", "/").lstrip("./")
    if normalized in PROTECTED_EXACT:
        return True
    if any(normalized.startswith(prefix) for prefix in PROTECTED_PREFIXES):
        return True
    return PurePosixPath(normalized).name == "conftest.py"


def classify_changed_paths(paths: list[str]) -> tuple[str, list[str]]:
    protected = sorted({p.replace("\\", "/").lstrip("./") for p in paths if is_protected_path(p)})
    if protected:
        return "HUMAN_MERGE_REQUIRED", protected
    return "AUTO_MERGE_ELIGIBLE", []


def _git_changed_files(base_ref: str) -> list[str]:
    proc = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git diff against {base_ref} failed")
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Classify whether changed files require human merge per ADR-0003."
    )
    parser.add_argument("--base", default="origin/main", help="Git base ref for diff comparison")
    parser.add_argument("--files", nargs="*", help="Explicit file list (skips git diff)")
    parser.add_argument(
        "--fail-on-protected",
        action="store_true",
        help="Exit 1 if any protected path is touched (for automated merge guards)",
    )
    args = parser.parse_args(argv)

    paths = list(args.files) if args.files is not None else _git_changed_files(args.base)
    verdict, protected = classify_changed_paths(paths)
    print(f"[MERGE POLICY] {verdict} (checked {len(paths)} changed file(s))")
    for item in protected:
        print(f"  - protected: {item}")

    if args.fail_on_protected and verdict == "HUMAN_MERGE_REQUIRED":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
