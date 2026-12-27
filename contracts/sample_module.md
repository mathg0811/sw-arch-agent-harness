# Contract: sample_module

- **Path:** `src/app_harness/modules/sample_module/` (public entry point: `api.py`)
- **Version:** `v1.0.0` (shared conventions: `contracts/_shared.md`)
- **Contract Tests:** `tests/contracts/test_sample_module_contract.py`
- **Owner / Approver:** `@mathg0811`

## 0. Machine-Verified Specification (`contract-spec`)
```json
{
  "module": "sample_module",
  "version": "1.0.0",
  "exports": [
    "AdapterProtocol",
    "AdapterResultProtocol",
    "SampleInput",
    "SampleOutput",
    "run_sample"
  ],
  "dataclasses": {
    "SampleInput": ["values"],
    "SampleOutput": ["score", "items"]
  },
  "functions": {
    "run_sample": {
      "params": ["payload", "adapter", "timeout_ms"],
      "param_types": {
        "payload": "SampleInput",
        "adapter": "AdapterProtocol",
        "timeout_ms": "Milliseconds"
      },
      "defaults": {"timeout_ms": "1000"},
      "returns": "SampleOutput"
    }
  },
  "errors": [
    "InvalidInputError",
    "DependencyTimeoutError",
    "DependencyFailureError",
    "ContractViolationError"
  ]
}
```

## 1. Scope Boundary (In Scope / Out of Scope)
- **In Scope:** Validate normalized input vectors, map injected adapter outputs into the domain schema, and normalize uncontracted adapter exceptions into the standard error hierarchy.
- **Out of Scope:** File/network I/O, retry backoff policies, global state storage, CLI output formatting.

## 2. Dependency Rules
- **Allowed:** Standard library (excluding external I/O modules), `shared/`, injected `AdapterProtocol`
- **Prohibited:** Direct imports of `apps/*` or `adapters/*`, another module's internals (`_*`), direct `os.environ`/`os.getenv` reads, direct external I/O calls

## 3. Public Interface / Endpoints (`api.py`, `__init__.py`)
| Symbol | Kind | Signature / Fields | Input Constraints (Units, Ranges, NaN) | Output Guarantees |
| :--- | :--- | :--- | :--- | :--- |
| `SampleInput` | Dataclass | `values: NormalizedVector` | Non-empty sequence of finite real numbers (no `NaN`/`Inf`, invalid types, or overflow) | Immutable (`frozen=True`) |
| `SampleOutput` | Dataclass | `score: FiniteFloat`, `items: list[FiniteFloat]` | — | Finite `float` `score`, non-null list of finite floats `items` |
| `AdapterResultProtocol` | Protocol | `score: FiniteFloat`, `items: list[FiniteFloat]` | Named adapter output object | Finite `score`, `list[float]` `items` |
| `AdapterProtocol` | Protocol | `infer(values: Sequence[FiniteFloat], timeout_ms: Milliseconds) -> AdapterResultProtocol` | Adapter raises `DependencyTimeoutError` when exceeding `timeout_ms` | `AdapterResultProtocol` |
| `run_sample` | Function | `run_sample(payload: SampleInput, adapter: AdapterProtocol, timeout_ms: Milliseconds = 1000) -> SampleOutput` | `timeout_ms > 0` (`int`, excluding `bool`), valid `payload` | `SampleOutput` |

## 4. Error Semantics
| Error Type | Trigger Condition | Retryable |
| :--- | :--- | :--- |
| `InvalidInputError` | Input schema, type, range, overflow, or `NaN`/`Inf` violation | No |
| `DependencyTimeoutError` | Adapter call exceeds `timeout_ms` (or raises `TimeoutError`) | Yes |
| `DependencyFailureError` | Adapter raises any external runtime/communication exception outside `ContractError` | Yes |
| `ContractViolationError` | Adapter output breaches schema or invariants | No |

## 5. Invariants
- No internal mutable state (calls are fully independent).
- No partial state remains on exception or timeout.

## 6. Mandatory Test Vectors
1. **Golden Valid Inputs:** Valid input vector returns finite `score` and `items` (`atol=1e-9`).
2. **Boundary & Negative Inputs:** `timeout_ms <= 0`, `bool` timeout, empty `values`, non-sequence (`values=5`), `OverflowError` magnitude (`10**400`), `NaN`, `Inf`, `-Inf` -> `InvalidInputError`.
3. **Fault Injection:** Adapter timeout (`DependencyTimeoutError` / `TimeoutError`) -> `DependencyTimeoutError`, external adapter failure (`ConnectionError`) -> `DependencyFailureError`, invalid/non-finite adapter output -> `ContractViolationError`.
4. **Invariants & Adapter Compliance:** Sequential call independence + real `InMemorySampleAdapter` compliance (including normal and timeout behavior).
