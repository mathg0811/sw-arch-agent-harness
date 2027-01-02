# Shared Contract Conventions

All `contracts/<module>.md` files follow the shared conventions below. Do not duplicate them into individual module contracts.

## 1. Numeric, Unit & Semantic Conventions (Preventing Implicit Cross-Module Mismatches)
- **Time:** MUST use explicit suffixes — `float` seconds (`_s`) or `int` milliseconds (`_ms`). Whenever clock semantics matter, **distinguish wall-clock time (`_utc_ms`) from monotonic time (`_mono_ms`)**.
- **Angles:** Radians (`_rad`) by default; degrees MUST carry an explicit `_deg` suffix.
- **Length / Coordinate Systems:** MUST specify meters (`_m`) or normalized/pixels (`_px`). Domains with multiple coordinate frames MUST specify the **reference frame (`frame_id`, e.g., camera vs. world)** in the contract.
- **Project-Baseline Primitives & Data Layout Invariants:** Contracts, `shared/`, and module interfaces outside `_funcs/` (`api.py`, `_ports.py`, `__init__.py`) use stdlib and neutral data primitives by default. A domain project MAY opt in a market-standard data primitive library (e.g., `numpy`, `pyarrow`) as a **Project-Baseline Primitive** ONLY when: (1) rationale and approval are recorded in `docs/ARCHITECTURE.md` and an ADR, (2) the library is declared in protected `pyproject.toml` under `[tool.arch_harness] boundary_primitives` (without modifying gate code), and (3) every contract using it specifies **mutability/ownership** (callers' arrays/buffers MUST NOT be mutated in place unless explicitly contracted) plus invariants for its data kind:
  - **Arrays:** `shape`, `dtype`, and axis meaning.
  - **Images:** array invariants plus channel order (`RGB` vs. `BGR`) and axis order (`HWC` vs. `CHW`).
  - **Tables:** column schema, nullability, and units.
  - **Indexing convention (`0-based` vs. `1-based`):** required only when indices cross the boundary.
  Pure internal compute acceleration (e.g., GPU tensors, C++/CUDA compute kernels) remains unrestricted inside `modules/*/_funcs/`; replaceable stateful runtimes and inference sessions belong behind `adapters/`. For general-purpose third-party helpers shared across modules without widening public boundaries, declare the library under `[tool.arch_harness] shared_compute_libraries` (applies strictly to `shared/funcs/`; keep shared domain model definitions inside one module).
- **Zero-Copy Interchange:** When copying neutral DTOs across boundaries creates a **measured bottleneck**, prefer a **library-neutral standard interchange protocol** (e.g., `DLPack` / Python Array API for tensors, Arrow C Data Interface for tables, `memoryview` for host buffers) or an **opaque adapter-owned buffer handle** over exposing framework-specific types in contracts. Every zero-copy boundary MUST declare ownership, mutability, lifetime/release rules, and (for accelerators) device/stream semantics; where zero-copy is mandatory, prohibit implicit copies (e.g., `copy=False`) and raise an error if sharing is impossible.
- **NaN / Inf:** Every floating-point input MUST raise `InvalidInputError` on `NaN` or `Inf` unless explicitly permitted by the contract.
- **Shared Cross-Module Boundary DTOs:** Core boundary data structures passed between two or more modules MUST be defined once in `src/<pkg>/shared/types.py` rather than duplicated per module, preventing parameter and type drift.

## 2. Standard Error Hierarchy (`src/<pkg>/shared/errors.py`)
| Error Type | Meaning | Retryable |
| :--- | :--- | :--- |
| `InvalidInputError` | Input schema, unit, range, overflow, or `NaN`/`Inf` violation | No |
| `DependencyTimeoutError` | Adapter or external I/O exceeded timeout budget | Yes |
| `DependencyFailureError` | Transient adapter or external I/O failure | Yes |
| `ContractViolationError` | Internal invariant or adapter output contract breach | No |

## 3. Persistent Data & Config Schema Evolution
- Config (YAML/JSON), result, cache, and checkpoint files persisted to disk or exchanged externally MUST declare a top-level **`schema_version`** field.
- **Cross-Flow Boundary Artifacts & Shared DTO Ownership:**
  - For apps/modules within the **same package**, shared DTO **fields/types** live in `src/<pkg>/shared/types.py` only; `contracts/_shared.md` documents only shared **semantics, units, and versioning rules** (never duplicate field lists here).
  - For **separate repositories/apps** exchanging persisted or wire artifacts (e.g., `DatasetManifest`, `ModelManifest`), define one versioned schema contract (`schema_version`) under `contracts/schemas/` (keeping it protected without colliding with top-level module `contracts/*.md`) and reference it by name in `docs/ARCHITECTURE.md` and `contracts/<mod>.md` without duplication.
- When a format evolves, provide either an **explicit migration path** for older versions or a **clear version-mismatch `InvalidInputError`** (silently overwriting with defaults is prohibited).

## 4. Shared Non-Functional Rules
- Modules MUST NOT read `os.environ` / `os.getenv` directly; they receive an immutable `Config` object assembled in `apps/`.
- On exception or timeout, release any allocated resources/handles and propagate standard errors upstream.
