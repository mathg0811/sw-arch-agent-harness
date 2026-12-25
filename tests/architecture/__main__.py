from __future__ import annotations

import sys
from pathlib import Path

from tests.architecture._registry import GATE_REGISTRY, REPO_ROOT, format_gate_failure


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    target_root = Path(args[0]).resolve() if args else REPO_ROOT
    failures: list[str] = []
    for spec in GATE_REGISTRY:
        violations = spec.check(target_root)
        if violations:
            failures.append(format_gate_failure(spec, violations))

    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1

    print(f"[ARCHITECTURE GATES PASSED] {len(GATE_REGISTRY)} gates verified at {target_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
