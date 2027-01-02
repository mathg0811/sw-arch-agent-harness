# Architecture

## 1. System Purpose & Non-Goals
- **Purpose:** A reference baseline demonstrating and enforcing a **3-Tier Architecture (`App > Module > Function`)** and contract-first mechanical gates inside a single project package (`src/app_harness/`, renamed to `src/<project>/` upon adoption).
- **Non-Goals:** Domain-specific business logic, runtime framework lock-in, or global mutable state management.

## 2. Layer Structure & Module Matrix
```text
src/<pkg>/                       # Single package namespace (prevents cross-project install collisions)
├── apps/<app>/                  # [Tier 1: App] Config loading/validation (config.py), adapter assembly (main.py), flow (flow.py)
├── modules/<mod>/               # [Tier 2: Module] 1:1 with contracts/<mod>.md
│   ├── __init__.py              #   Re-exports only contracted public symbols via __all__
│   ├── api.py                   #   Module entry point (public API / endpoints)
│   ├── _ports.py                #   Structural Protocol required from external adapters
│   └── _funcs/                  #   Module-private internal functions (blocked from apps & other modules)
├── adapters/<adp>/              # Isolates external SDKs, DBs, hardware, model runtimes & I/O (returns own DTOs)
└── shared/                      # [Tier 3 Shared] errors.py, types.py, logging.py, funcs/ (pure shared functions)
```

| Name | Layer | Responsibility | Contract | Allowed Dependencies |
| :--- | :--- | :--- | :--- | :--- |
| `sample_app` | `App` | (Reference) Config loading (`config.py`), adapter assembly (`main.py`), module orchestration (`flow.py`) | — (SIL verified) | `modules`, `adapters`, `shared` |
| `sample_module` | `Module` | (Reference) Input vector validation, adapter output schema mapping, exception normalization | `contracts/sample_module.md` | `shared`, injected `AdapterProtocol` |
| `sample_adapter` | `Adapter` | (Reference) Simulates external runtime/I/O boundary and returns `AdapterInferenceResult` | — (structural match) | `shared` |

## 3. Key Runtime Flow
> **Multi-flow / multi-app projects:** Do NOT split architecture docs per flow or interface. Keep every app flow (e.g., Data / Train / Runtime / Eval) and the names of cross-flow handoff artifacts here in §3 as the single top-level map, without duplicating field-level schemas (which live in `contracts/_shared.md` and `contracts/<mod>.md`).
```text
apps/sample_app/main.py  [Load immutable AppConfig & assemble adapter once at startup (build_default_adapter)]
   └─▶ apps/sample_app/flow.py  [Pass injected adapter and input to module]
          └─▶ modules/sample_module/api.py (run_sample)
                 ├─ 1) Validate input via _funcs/validation.py + shared/funcs/numeric.py
                 ├─ 2) Call adapter.infer(...) (AdapterProtocol) -> adapters/sample_adapter/adapter.py
                 └─ 3) Verify AdapterInferenceResult invariants & return SampleOutput (normalize uncontracted errors)
```

## 4. Prohibited Dependencies & Operational Boundaries
- **Dependencies (enforced by `tests/architecture/test_boundaries.py`):** No direct `modules <-> adapters` imports, no `modules`/`adapters` -> `apps`, no `shared` -> upper layers, no circular module dependencies, and no `apps`/other modules -> `modules/*/_*`.
- **Configuration & Environment Variables:** Load config files (with `schema_version` validation) and environment variables ONLY in `apps/<app>/config.py`, validate Fail-Fast into an immutable `AppConfig`, and inject downstream (`os.environ`/`os.getenv` banned in `modules/`, `adapters/`, and `shared/`).
- **Structured Logging & Error Boundaries:** `shared/logging.py` provides a zero-dependency structured JSON logger as the default option (swappable with `structlog`/OpenTelemetry per project). Structured events are emitted at `apps/` (start/complete/fail) and `adapters/` (external call boundaries). Direct `print()` calls in `modules/` and `shared/` are blocked, and exceptions MUST propagate upstream without being swallowed.
- **External I/O Isolation & Role-Based Dependency Boundary:** Keep the application core small by adopting proven libraries behind independent contracts rather than reimplementing low-level primitives; spin out large independent subsystems into standalone Git apps consumed via adapters. Place libraries by **what the code does (role & side effects)**, not by how many modules use them:

| Role / Boundary | Examples | Location | Notes |
| :--- | :--- | :--- | :--- |
| **Boundaries & Config** | `contracts/`, `shared/`, `modules/*/{api,_ports,__init__}.py`, YAML/JSON config | Stdlib + neutral primitives by default (`[tool.arch_harness] boundary_primitives`) | Opt-in procedure lives in `contracts/_shared.md` §1; gate code stays unmodified across projects |
| **Pure In-Memory Compute** | `numpy`, `scipy`, pure `cv2` math/image ops (`resize`, `warpAffine`, `cvtColor`), `torch` math/loss/model computation | `modules/*/_funcs/` (regardless of consumer count) | Keep shared model definitions (e.g., train + eval) in **one module** with separate public functions. General-purpose third-party helpers used by 2+ modules may live in `shared/funcs/` only via `[tool.arch_harness] shared_compute_libraries` (never widens `api.py`/`shared/types.py`) |
| **External I/O, Hardware, Replaceable Stateful Runtimes & External Apps** | DB/HTTP/file/cloud SDKs, `cv2.VideoCapture`/`imread`, `torch.load`/`save`, `np.load`, inference sessions (`onnxruntime`/TensorRT), separate Git apps | `adapters/`, injected via `_ports.py` | **Example:** training and evaluation modules may both run `torch` ops in `_funcs/`, while checkpoint/dataset I/O and swappable inference sessions live in `adapters/`. Config file loading stays allowed in `apps/*/config.py` |
- **Resource Lifecycle & Timeouts:** Heavy adapters and model runtimes are assembled once at the app entry point and injected rather than instantiated per request. Specific resource-teardown patterns and timeout policies belong to each concrete app's requirements and are deliberately not over-prescribed in the base template.
- **Physical Brakes:** Under `src/`, single file <= 500 lines, function complexity (`C901<=10`, `PLR0912<=12`, `PLR0913<=6`, `PLR0915<=50`), numbered split filenames (`part_0.py`, etc.), and duplicate helper functions are mechanically blocked.

## 5. Multi-App Composition & ADR Index
- When composing multiple independent apps into a larger system, each app owns a distinct package namespace (`src/<project>/`) and is consumed exclusively through **version-pinned public packages / APIs**.
- **ADR Index:**
  - `docs/adr/0000-template.md`
  - `docs/adr/0001-package-namespace-and-port-isolation.md`
  - `docs/adr/0002-architecture-gate-scope-and-false-positive-boundaries.md`
  - `docs/adr/0003-tiered-merge-policy-and-h1-closure.md`
  - `docs/adr/0004-external-dependency-tiers-and-adapter-boundaries.md`
  - `docs/adr/0005-whole-invariant-self-check-evidence.md`
